from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict

from app.models.evaluation import DimensionScore
from app.models.experiment import Experiment
from app.models.trace import CognitiveTrace


class CognitiveDimensionEvaluator(ABC):
    name: str
    dimension: str

    @abstractmethod
    async def evaluate(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
        raw_response: str,
    ) -> DimensionScore:
        ...
