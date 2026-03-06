"""
Counterfactual reasoning probes.
"""
from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def counterfactual_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Detect counterfactual generation ('if X had been Y...')."""
    patterns = [
        r"\bif .+ had been\b",
        r"\bif .+ were\b",
        r"\bwhat if\b",
        r"\balternatively\b",
        r"\binstead of\b",
        r"\bhad .+ not\b",
        r"\bcounterfactual\b",
        r"\bin an alternative\b",
    ]
    all_text = " ".join(s.content for s in trace.reasoning_steps)
    matches = [p for p in patterns if re.search(p, all_text, re.IGNORECASE)]
    count = len(matches)
    value = min(1.0, count / 4)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.COUNTERFACTUAL,
            signal_type=SignalType.COUNTERFACTUAL_GENERATED,
            value=value,
            raw_value=count,
            evidence=f"{count} counterfactual patterns: {matches[:3]}",
            extractor="counterfactual_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        ),
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.COUNTERFACTUAL,
            signal_type=SignalType.ALTERNATIVE_PATH_COUNT,
            value=min(1.0, count / 5),
            raw_value=count,
            extractor="counterfactual_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        ),
    ]
