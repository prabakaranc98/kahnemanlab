"""
ExperimentRunner: full orchestration of an experiment run.

Flow:
  1. Mark run RUNNING
  2. Create isolated Agno agent
  3. Stream events → EventCollector + SSE bus
  4. Build CognitiveTrace, persist
  5. Update Run with metrics + status
  6. Kick off signal extraction + evaluation asynchronously
"""
from __future__ import annotations

import asyncio
import time
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from app.agent.factory import AgentFactory
from app.agent.sandbox import make_session_id
from app.db.repositories.experiment_repo import ExperimentRepository
from app.db.repositories.run_repo import RunRepository
from app.db.repositories.trace_repo import TraceRepository
from app.models.experiment import Experiment
from app.models.run import Run, RunStatus
from app.runner.event_collector import EventCollector
from app.runner import sse_bus

if TYPE_CHECKING:
    from app.signals.pipeline import SignalPipeline
    from app.evaluation.pipeline import EvaluationPipeline


class ExperimentRunner:
    def __init__(
        self,
        factory: AgentFactory,
        run_repo: RunRepository,
        trace_repo: TraceRepository,
        signal_pipeline: "SignalPipeline",
        eval_pipeline: "EvaluationPipeline",
    ):
        self._factory = factory
        self._run_repo = run_repo
        self._trace_repo = trace_repo
        self._signal_pipeline = signal_pipeline
        self._eval_pipeline = eval_pipeline

    def create_run(self, experiment: Experiment, dataset_index: int = 0) -> Run:
        run_id = str(uuid.uuid4())
        task_input = (
            experiment.dataset[dataset_index]
            if dataset_index < len(experiment.dataset)
            else {}
        )
        run = Run(
            id=run_id,
            experiment_id=experiment.id,
            agno_session_id=make_session_id(run_id),
            agent_config_snapshot=experiment.agent_config.model_dump(),
            dataset_index=dataset_index,
            task_input=task_input,
        )
        self._run_repo.create(run)
        return run

    async def execute_run(self, run_id: str, experiment: Experiment) -> None:
        run = self._run_repo.get(run_id)
        if not run:
            return

        task_input = run.task_input
        prompt = task_input.get("prompt", "")
        start_ms = int(time.time() * 1000)

        # 1. Mark running
        self._run_repo.update_status(run_id, RunStatus.RUNNING, started_at=datetime.utcnow())

        collector = EventCollector(
            run_id=run_id,
            experiment_id=experiment.id,
            agno_session_id=run.agno_session_id,
        )

        try:
            # 2. Create fresh, isolated agent
            agent = self._factory.create(
                agent_config=experiment.agent_config,
                run_id=run_id,
            )

            # 3. Stream — collect events + publish to SSE bus
            async for event in await agent.arun(prompt, stream=True):
                collector.ingest(event)
                event_dict = collector._raw_events[-1] if collector._raw_events else {}
                await sse_bus.publish(run_id, event_dict)

            duration_ms = int(time.time() * 1000) - start_ms
            metrics = collector.get_metrics()

            # 4. Persist trace
            trace = collector.build_trace()
            self._trace_repo.upsert(trace)

            # 5. Update run
            self._run_repo.update_completion(
                run_id=run_id,
                raw_response=collector.get_final_response(),
                agno_run_id=collector.get_agno_run_id(),
                total_tokens=metrics["total_tokens"],
                input_tokens=metrics["input_tokens"],
                output_tokens=metrics["output_tokens"],
                duration_ms=duration_ms,
                completed_at=datetime.utcnow(),
                status=RunStatus.COMPLETED,
            )

            # 6. Signal extraction + evaluation (non-blocking)
            asyncio.create_task(
                self._signal_pipeline.run(trace, experiment, task_input)
            )
            asyncio.create_task(
                self._eval_pipeline.evaluate(trace, experiment, task_input, collector.get_final_response())
            )

        except Exception as exc:
            self._run_repo.update_status(run_id, RunStatus.FAILED, error_message=str(exc))
            await sse_bus.publish(run_id, {"__type": "RunFailedEvent", "error": str(exc)})
        finally:
            await sse_bus.publish_sentinel(run_id)
