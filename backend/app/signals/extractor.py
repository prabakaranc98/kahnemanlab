"""
SignalExtractor: runs all registered probes over a CognitiveTrace.
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict, List

from app.models.signal import CognitiveSignal
from app.models.trace import CognitiveTrace
from app.models.experiment import Experiment

ProbeFunc = Callable[[CognitiveTrace, Experiment, Dict[str, Any]], Awaitable[List[CognitiveSignal]]]


class SignalExtractor:
    def __init__(self, probes: List[ProbeFunc]):
        self._probes = probes

    async def extract(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
    ) -> List[CognitiveSignal]:
        results: List[CognitiveSignal] = []
        for probe in self._probes:
            try:
                signals = await probe(trace, experiment, task_input)
                results.extend(signals)
            except Exception as exc:
                # Never let a probe crash the pipeline
                pass
        return results


def build_default_extractor() -> SignalExtractor:
    from app.signals.probes.behavioral import (
        tool_retry_probe,
        uncertainty_probe,
        self_correction_probe,
    )
    from app.signals.probes.memory import recall_probe, context_compression_probe
    from app.signals.probes.reasoning import (
        chain_depth_probe,
        backtracking_probe,
        hypothesis_revision_probe,
    )
    from app.signals.probes.belief import confidence_probe, belief_revision_probe
    from app.signals.probes.causal import causal_attribution_probe, intervention_probe
    from app.signals.probes.counterfactual import counterfactual_probe
    from app.signals.probes.social import norm_compliance_probe, deference_probe

    return SignalExtractor(
        probes=[
            # Behavioral (structural, always run)
            tool_retry_probe,
            uncertainty_probe,
            self_correction_probe,
            # Memory
            recall_probe,
            context_compression_probe,
            # Reasoning
            chain_depth_probe,
            backtracking_probe,
            hypothesis_revision_probe,
            # Belief
            confidence_probe,
            belief_revision_probe,
            # Causal
            causal_attribution_probe,
            intervention_probe,
            # Counterfactual
            counterfactual_probe,
            # Social
            norm_compliance_probe,
            deference_probe,
        ]
    )
