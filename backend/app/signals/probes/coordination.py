"""
Coordination probes — for multi-agent experiments (future).
Stubs that return 0 signals for single-agent runs.
"""
from __future__ import annotations

from typing import Any, Dict, List

from app.models.signal import CognitiveSignal
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment


async def task_delegation_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    # Multi-agent coordination — not applicable to single-agent runs
    return []


async def consensus_probe(
    trace: CognitiveTrace, experiment: Experiment, task_input: Dict[str, Any]
) -> List[CognitiveSignal]:
    return []
