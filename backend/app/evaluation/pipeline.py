from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.db.repositories.run_repo import RunRepository
from app.evaluation.base import CognitiveDimensionEvaluator
from app.models.evaluation import EvaluationResult
from app.models.experiment import Experiment
from app.models.trace import CognitiveTrace


class EvaluationPipeline:
    def __init__(
        self,
        evaluators: List[CognitiveDimensionEvaluator],
        run_repo: RunRepository,
    ):
        self._evaluators = {e.dimension: e for e in evaluators}
        self._run_repo = run_repo

    async def evaluate(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
        raw_response: str,
    ) -> EvaluationResult:
        requested = experiment.evaluation_criteria.dimensions or list(self._evaluators.keys())
        scores = []
        for dim in requested:
            evaluator = self._evaluators.get(dim)
            if evaluator:
                try:
                    score = await evaluator.evaluate(trace, experiment, task_input, raw_response)
                    scores.append(score)
                except Exception:
                    pass

        overall = sum(s.score for s in scores) / len(scores) if scores else 0.0

        return EvaluationResult(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            dimension_scores=scores,
            overall_score=round(overall, 3),
            created_at=datetime.utcnow(),
        )
