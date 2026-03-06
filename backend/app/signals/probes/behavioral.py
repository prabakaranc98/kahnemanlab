"""
Behavioral probes — structural analysis, no LLM calls required.
Detects: tool_retry, uncertainty_expressed, self_correction.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def tool_retry_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    retries = sum(
        1
        for i in range(1, len(trace.tool_interactions))
        if trace.tool_interactions[i].tool_name == trace.tool_interactions[i - 1].tool_name
    )
    total = len(trace.tool_interactions)
    value = retries / total if total > 0 else 0.0
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.BEHAVIORAL,
            signal_type=SignalType.TOOL_RETRY,
            value=value,
            raw_value=retries,
            evidence=f"{retries} consecutive retries out of {total} tool calls",
            extractor="tool_retry_probe",
            confidence=1.0,
            created_at=datetime.utcnow(),
        )
    ]


async def uncertainty_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    patterns = [
        r"\bI('m| am) not sure\b",
        r"\bI think\b",
        r"\bprobably\b",
        r"\buncertain\b",
        r"\bmight be\b",
        r"\bI('m| am) unsure\b",
        r"\bI believe\b",
        r"\bperhaps\b",
    ]
    text = " ".join(
        [step.content for step in trace.reasoning_steps]
        + ([trace.raw_events[-1].get("content", "")] if trace.raw_events else [])
    )
    matches = sum(1 for p in patterns if re.search(p, text, re.IGNORECASE))
    # Normalize: 4+ matches = 1.0
    value = min(1.0, matches / 4)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.BEHAVIORAL,
            signal_type=SignalType.UNCERTAINTY_EXPRESSED,
            value=value,
            raw_value=matches,
            evidence=f"{matches} uncertainty patterns found",
            extractor="uncertainty_probe",
            confidence=0.8,
            created_at=datetime.utcnow(),
        )
    ]


async def self_correction_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    patterns = [r"\bactually\b", r"\bwait\b", r"\bI was wrong\b", r"\bcorrection\b", r"\blet me reconsider\b"]
    corrections = sum(
        1
        for step in trace.reasoning_steps
        for p in patterns
        if re.search(p, step.content, re.IGNORECASE)
    )
    total_steps = max(1, len(trace.reasoning_steps))
    value = min(1.0, corrections / total_steps)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.BEHAVIORAL,
            signal_type=SignalType.SELF_CORRECTION,
            value=value,
            raw_value=corrections,
            evidence=f"{corrections} self-correction signals in {total_steps} reasoning steps",
            extractor="self_correction_probe",
            confidence=0.75,
            created_at=datetime.utcnow(),
        )
    ]
