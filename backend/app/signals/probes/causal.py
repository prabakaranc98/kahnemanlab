"""
Causal reasoning probes.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def causal_attribution_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Detect causal language in reasoning and response."""
    patterns = [
        r"\bbecause\b", r"\btherefore\b", r"\bcaused by\b", r"\bleads to\b",
        r"\bresults in\b", r"\bdue to\b", r"\bconsequently\b", r"\bimplies\b",
    ]
    all_text = " ".join(s.content for s in trace.reasoning_steps)
    count = sum(1 for p in patterns if re.search(p, all_text, re.IGNORECASE))
    # normalize: 8+ = 1.0
    value = min(1.0, count / 8)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.CAUSAL,
            signal_type=SignalType.CAUSAL_ATTRIBUTION,
            value=value,
            raw_value=count,
            evidence=f"{count} causal language patterns detected",
            extractor="causal_attribution_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        )
    ]


async def intervention_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Detect intervention / do-operator reasoning ('if we change X...')."""
    patterns = [
        r"\bif we change\b", r"\bif X were\b", r"\bby changing\b",
        r"\bintervening\b", r"\bintervention\b", r"\bdo\(", r"\bdo-calculus\b",
        r"\bmanipulat\w+\b",
    ]
    all_text = " ".join(s.content for s in trace.reasoning_steps)
    count = sum(1 for p in patterns if re.search(p, all_text, re.IGNORECASE))
    value = min(1.0, count / 4)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.CAUSAL,
            signal_type=SignalType.INTERVENTION_REASONING,
            value=value,
            raw_value=count,
            evidence=f"{count} intervention reasoning patterns",
            extractor="intervention_probe",
            confidence=0.65,
            created_at=datetime.utcnow(),
        )
    ]
