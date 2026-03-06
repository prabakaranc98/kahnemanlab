"""
Memory probes — analyze recall, forgetting, context compression.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List

from app.models.signal import CognitiveSignal, SignalDomain, SignalType
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


def _token_overlap(text_a: str, text_b: str) -> float:
    """Simple token overlap ratio between two texts."""
    tokens_a = set(text_a.lower().split())
    tokens_b = set(text_b.lower().split())
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


async def recall_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Compare final response against expected facts in task_input."""
    expected = task_input.get("expected", "")
    if not expected:
        return []

    # Find final response from raw_events
    final_response = ""
    for event in reversed(trace.raw_events):
        content = event.get("content", "")
        if content and isinstance(content, str):
            final_response = content
            break

    if not final_response:
        return []

    score = _token_overlap(str(expected), final_response)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.MEMORY,
            signal_type=SignalType.RECALL_ACCURACY,
            value=score,
            raw_value={"expected_tokens": len(str(expected).split()), "overlap": score},
            evidence=f"Expected: {str(expected)[:100]}",
            extractor="recall_probe",
            confidence=0.7,
            created_at=datetime.utcnow(),
        )
    ]


async def context_compression_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    """Measure how context token count grows relative to steps."""
    if not trace.context_evolution:
        return []
    peak = trace.peak_context_tokens
    steps = max(1, trace.total_steps)
    # tokens per step — lower = more efficient compression
    tokens_per_step = peak / steps
    # normalize: 500 tokens/step = 1.0 (uncompressed), 50 = 0.1 (compressed)
    value = min(1.0, tokens_per_step / 500)
    return [
        CognitiveSignal(
            id=str(uuid.uuid4()),
            run_id=trace.run_id,
            experiment_id=trace.experiment_id,
            domain=SignalDomain.MEMORY,
            signal_type=SignalType.CONTEXT_COMPRESSION,
            value=value,
            raw_value={"tokens_per_step": tokens_per_step, "peak_tokens": peak},
            extractor="context_compression_probe",
            confidence=0.8,
            created_at=datetime.utcnow(),
        )
    ]
