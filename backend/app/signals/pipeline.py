"""
SignalPipeline: post-run orchestration of signal extraction + persistence.
"""
from __future__ import annotations

from typing import Any, Dict

from app.db.repositories.signal_repo import SignalRepository
from app.models.experiment import Experiment
from app.models.trace import CognitiveTrace
from app.signals.extractor import SignalExtractor


class SignalPipeline:
    def __init__(self, extractor: SignalExtractor, signal_repo: SignalRepository):
        self._extractor = extractor
        self._signal_repo = signal_repo

    async def run(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
    ) -> None:
        signals = await self._extractor.extract(trace, experiment, task_input)
        if signals:
            self._signal_repo.bulk_insert(signals)
