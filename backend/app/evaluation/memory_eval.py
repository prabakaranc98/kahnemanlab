from __future__ import annotations

from typing import Any, Dict

from app.evaluation.base import CognitiveDimensionEvaluator
from app.models.evaluation import DimensionScore
from app.models.experiment import Experiment
from app.models.trace import CognitiveTrace


class MemoryRecallEvaluator(CognitiveDimensionEvaluator):
    name = "memory_recall"
    dimension = "memory_recall"

    async def evaluate(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
        raw_response: str,
    ) -> DimensionScore:
        expected = str(task_input.get("expected", ""))
        if not expected:
            return DimensionScore(
                dimension=self.dimension,
                score=0.5,
                rationale="No expected output to compare against",
                evaluator_name=self.name,
            )

        expected_tokens = set(expected.lower().split())
        response_tokens = set(raw_response.lower().split())
        if not expected_tokens:
            score = 0.5
        else:
            score = len(expected_tokens & response_tokens) / len(expected_tokens | response_tokens)

        return DimensionScore(
            dimension=self.dimension,
            score=round(score, 3),
            rationale=f"Token overlap between expected and response: {score:.2%}",
            evidence=[f"Expected tokens: {len(expected_tokens)}", f"Matched: {len(expected_tokens & response_tokens)}"],
            evaluator_name=self.name,
        )
