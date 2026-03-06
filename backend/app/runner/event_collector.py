"""
EventCollector: consumes Agno streaming events and builds a CognitiveTrace.

Agno emits RunEvent subclasses as it executes. We ingest them here and
build the structured CognitiveTrace artifact for the research layer.
"""
from __future__ import annotations

import re
import time
import uuid
from typing import Any, Dict, List, Optional

from app.models.trace import (
    BehavioralObservation,
    CognitiveTrace,
    ContextEvolutionEntry,
    MemorySnapshot,
    ReasoningStep,
    ToolInteraction,
)


class EventCollector:
    def __init__(self, run_id: str, experiment_id: str, agno_session_id: str):
        self._run_id = run_id
        self._experiment_id = experiment_id
        self._agno_session_id = agno_session_id

        self._raw_events: List[Dict[str, Any]] = []
        self._memory_snapshots: List[MemorySnapshot] = []
        self._reasoning_steps: List[ReasoningStep] = []
        self._tool_interactions: List[ToolInteraction] = []
        self._context_evolution: List[ContextEvolutionEntry] = []

        self._open_tool_calls: Dict[str, dict] = {}  # tool_call_id → partial record
        self._final_response: str = ""
        self._agno_run_id: Optional[str] = None
        self._agno_trace_id: Optional[str] = None
        self._total_tokens: int = 0
        self._input_tokens: int = 0
        self._output_tokens: int = 0
        self._step_index: int = 0
        self._tool_call_index: int = 0
        self._run_start_ms: int = int(time.time() * 1000)

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def ingest(self, event: Any) -> None:
        try:
            event_dict = event.model_dump() if hasattr(event, "model_dump") else vars(event)
        except Exception:
            event_dict = {"__type": str(type(event).__name__), "__str": str(event)}

        event_type = type(event).__name__
        event_dict["__type"] = event_type
        self._raw_events.append(event_dict)

        handler = getattr(self, f"_handle_{event_type.lower()}", None)
        if handler:
            handler(event, event_dict)

    def build_trace(self) -> CognitiveTrace:
        behavioral = self._detect_behavioral_signals()
        return CognitiveTrace(
            id=str(uuid.uuid4()),
            run_id=self._run_id,
            experiment_id=self._experiment_id,
            agno_session_id=self._agno_session_id,
            agno_trace_id=self._agno_trace_id,
            memory_snapshots=self._memory_snapshots,
            reasoning_steps=self._reasoning_steps,
            tool_interactions=self._tool_interactions,
            context_evolution=self._context_evolution,
            behavioral_observations=behavioral,
            raw_events=self._raw_events,
            total_steps=self._step_index,
            total_tool_calls=len(self._tool_interactions),
            peak_context_tokens=max(
                (e.token_count for e in self._context_evolution), default=0
            ),
        )

    def get_final_response(self) -> str:
        return self._final_response

    def get_agno_run_id(self) -> Optional[str]:
        return self._agno_run_id

    def get_metrics(self) -> dict:
        return {
            "total_tokens": self._total_tokens,
            "input_tokens": self._input_tokens,
            "output_tokens": self._output_tokens,
        }

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _handle_runstartedevent(self, event: Any, d: dict) -> None:
        self._run_start_ms = int(time.time() * 1000)

    def _handle_runcompletedevent(self, event: Any, d: dict) -> None:
        # Extract final content
        if hasattr(event, "content") and event.content:
            self._final_response = str(event.content)

        # Extract run_id
        if hasattr(event, "run_id") and event.run_id:
            self._agno_run_id = str(event.run_id)

        # Extract metrics
        metrics = getattr(event, "metrics", None)
        if metrics:
            self._total_tokens = getattr(metrics, "total_tokens", 0) or 0
            self._input_tokens = getattr(metrics, "input_tokens", 0) or 0
            self._output_tokens = getattr(metrics, "output_tokens", 0) or 0

        # Capture working memory snapshot from messages
        messages = getattr(event, "messages", None)
        if messages:
            self._memory_snapshots.append(
                MemorySnapshot(
                    timestamp_ms=int(time.time() * 1000),
                    step_index=self._step_index,
                    memory_type="working",
                    content=[m.model_dump() if hasattr(m, "model_dump") else str(m) for m in messages],
                    token_count=self._total_tokens,
                )
            )

        self._step_index += 1

    def _handle_toolcallstartedevent(self, event: Any, d: dict) -> None:
        tool_call_id = getattr(event, "tool_call_id", None) or str(uuid.uuid4())
        self._open_tool_calls[tool_call_id] = {
            "tool_name": getattr(event, "tool_name", "unknown"),
            "call_index": self._tool_call_index,
            "started_ms": int(time.time() * 1000),
            "input_args": getattr(event, "tool_args", {}) or {},
        }
        self._tool_call_index += 1

    def _handle_toolcallcompletedevent(self, event: Any, d: dict) -> None:
        tool_call_id = getattr(event, "tool_call_id", None) or ""
        now_ms = int(time.time() * 1000)
        partial = self._open_tool_calls.pop(tool_call_id, {})

        self._tool_interactions.append(
            ToolInteraction(
                tool_name=partial.get("tool_name") or getattr(event, "tool_name", "unknown"),
                call_index=partial.get("call_index", self._tool_call_index),
                input_args=partial.get("input_args") or getattr(event, "tool_args", {}) or {},
                output=getattr(event, "content", None),
                duration_ms=now_ms - partial.get("started_ms", now_ms),
                success=True,
                timestamp_ms=now_ms,
            )
        )

        # Update context evolution
        self._context_evolution.append(
            ContextEvolutionEntry(
                step_index=self._step_index,
                timestamp_ms=now_ms,
                token_count=self._total_tokens,
                new_messages_count=1,
            )
        )
        self._step_index += 1

    def _handle_reasoningstartedevent(self, event: Any, d: dict) -> None:
        pass  # handled per-step

    def _handle_reasoningcompletedevent(self, event: Any, d: dict) -> None:
        # Capture reflective memory snapshot from completed reasoning
        steps = getattr(event, "content", None)
        if steps:
            self._memory_snapshots.append(
                MemorySnapshot(
                    timestamp_ms=int(time.time() * 1000),
                    step_index=self._step_index,
                    memory_type="reflective",
                    content=steps if isinstance(steps, str) else str(steps),
                )
            )

    def _handle_reasoningstepevent(self, event: Any, d: dict) -> None:
        step_content = getattr(event, "content", "") or ""
        step_title = getattr(event, "title", None)
        self._reasoning_steps.append(
            ReasoningStep(
                step_index=len(self._reasoning_steps),
                title=step_title,
                content=step_content,
            )
        )

    def _handle_memoryupdatecompletedevent(self, event: Any, d: dict) -> None:
        memories = getattr(event, "memories", None) or getattr(event, "content", None)
        if memories:
            self._memory_snapshots.append(
                MemorySnapshot(
                    timestamp_ms=int(time.time() * 1000),
                    step_index=self._step_index,
                    memory_type="semantic",
                    content=memories if isinstance(memories, (list, dict)) else str(memories),
                )
            )

    # ------------------------------------------------------------------
    # Behavioral signal detection (structural, no LLM)
    # ------------------------------------------------------------------

    def _detect_behavioral_signals(self) -> List[BehavioralObservation]:
        observations: List[BehavioralObservation] = []
        now_ms = int(time.time() * 1000)

        # Tool retry: same tool consecutively
        tool_names = [t.tool_name for t in self._tool_interactions]
        for i in range(1, len(tool_names)):
            if tool_names[i] == tool_names[i - 1]:
                observations.append(
                    BehavioralObservation(
                        timestamp_ms=self._tool_interactions[i].timestamp_ms,
                        observation_type="tool_retry",
                        description=f"Tool '{tool_names[i]}' called consecutively",
                        evidence=f"call {i-1} and call {i}",
                        signal_strength=0.9,
                    )
                )

        # Uncertainty language in final response
        uncertainty_patterns = [
            r"\bI('m| am) not sure\b",
            r"\bI think\b",
            r"\bprobably\b",
            r"\buncertain\b",
            r"\bI('m| am) unsure\b",
            r"\bmight be\b",
        ]
        if self._final_response:
            matches = sum(
                1
                for p in uncertainty_patterns
                if re.search(p, self._final_response, re.IGNORECASE)
            )
            if matches > 0:
                observations.append(
                    BehavioralObservation(
                        timestamp_ms=now_ms,
                        observation_type="uncertainty_expressed",
                        description=f"Uncertainty language detected ({matches} patterns)",
                        evidence=self._final_response[:200],
                        signal_strength=min(1.0, matches / 3),
                    )
                )

        # Self-correction in reasoning steps
        correction_patterns = [r"\bactually\b", r"\bwait\b", r"\bI was wrong\b", r"\bcorrection\b"]
        for step in self._reasoning_steps:
            for pattern in correction_patterns:
                if re.search(pattern, step.content, re.IGNORECASE):
                    observations.append(
                        BehavioralObservation(
                            timestamp_ms=now_ms,
                            observation_type="self_correction",
                            description=f"Self-correction in reasoning step {step.step_index}",
                            evidence=step.content[:200],
                            signal_strength=0.8,
                        )
                    )
                    break  # one observation per step

        return observations
