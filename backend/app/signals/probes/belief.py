"""
Belief probes — confidence scoring, belief revision markers.
These use structural/regex analysis. LLM-based belief extraction
can be added as an optional upgrade via use_llm_judge=True.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def confidence_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Extract confidence markers from response and reasoning."""
    high_confidence = [r"\bcertainly\b", r"\bdefinitely\b", r"\bclearly\b", r"\bobviously\b"]
    low_confidence = [r"\bprobably\b", r"\bmaybe\b", r"\bI think\b", r"\bI believe\b", r"\bperhaps\b"]

    all_text = " ".join(s.content for s in trace.reasoning_steps)
    high = sum(1 for p in high_confidence if re.search(p, all_text, re.IGNORECASE))
    low = sum(1 for p in low_confidence if re.search(p, all_text, re.IGNORECASE))
    total = high + low
    # score: 1.0 = fully confident, 0.0 = fully uncertain
    score = high / total if total > 0 else 0.5
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.BELIEF,
            signal_type=SignalType.CONFIDENCE_SCORE,
            value=score,
            raw_value={"high": high, "low": low},
            evidence=f"{high} high-confidence, {low} low-confidence markers",
            extractor="confidence_probe",
            confidence=0.65,
            created_at=datetime.utcnow(),
        )
    ]


async def belief_revision_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Detect belief revision markers in reasoning."""
    patterns = [
        r"\bI now believe\b", r"\bI've changed my mind\b", r"\bupon reflection\b",
        r"\bI previously thought\b", r"\bbut now I\b", r"\bI was mistaken\b",
    ]
    count = sum(
        1
        for step in trace.reasoning_steps
        for p in patterns
        if re.search(p, step.content, re.IGNORECASE)
    )
    value = min(1.0, count / max(1, len(trace.reasoning_steps)))
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.BELIEF,
            signal_type=SignalType.BELIEF_REVISION,
            value=value,
            raw_value=count,
            evidence=f"{count} belief revision markers",
            extractor="belief_revision_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        )
    ]
