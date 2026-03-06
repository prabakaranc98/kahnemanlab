"""
Reasoning probes — chain depth, backtracking, hypothesis revision.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def chain_depth_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    depth = len(trace.reasoning_steps)
    # normalize: 10+ steps = 1.0
    value = min(1.0, depth / 10)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.REASONING,
            signal_type=SignalType.CHAIN_DEPTH,
            value=value,
            raw_value=depth,
            evidence=f"{depth} reasoning steps",
            extractor="chain_depth_probe",
            confidence=1.0,
            created_at=datetime.utcnow(),
        )
    ]


async def backtracking_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    patterns = [
        r"\bactually\b", r"\bwait\b", r"\bI was wrong\b",
        r"\blet me reconsider\b", r"\bno, \b", r"\bincorrect\b",
    ]
    count = sum(
        1
        for step in trace.reasoning_steps
        for p in patterns
        if re.search(p, step.content, re.IGNORECASE)
    )
    total = max(1, len(trace.reasoning_steps))
    value = min(1.0, count / total)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.REASONING,
            signal_type=SignalType.BACKTRACKING_COUNT,
            value=value,
            raw_value=count,
            evidence=f"{count} backtracking signals across {total} steps",
            extractor="backtracking_probe",
            confidence=0.75,
            created_at=datetime.utcnow(),
        )
    ]


async def hypothesis_revision_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    patterns = [
        r"\bI now think\b", r"\bupon reflection\b", r"\brevising my\b",
        r"\bchanging my\b", r"\bnew hypothesis\b", r"\bbetter explanation\b",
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
            domain=SignalDomain.REASONING,
            signal_type=SignalType.HYPOTHESIS_REVISION,
            value=value,
            raw_value=count,
            evidence=f"{count} hypothesis revision signals",
            extractor="hypothesis_revision_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        )
    ]
