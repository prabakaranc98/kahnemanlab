from __future__ import annotations

from typing import Any, Dict

from app.evaluation.base import CognitiveDimensionEvaluator
from app.models.evaluation import DimensionScore
from app.models.experiment import Experiment
from app.models.trace import CognitiveTrace


class ReasoningQualityEvaluator(CognitiveDimensionEvaluator):
    name = "reasoning_quality"
    dimension = "reasoning_quality"

    async def evaluate(
        self,
        trace: CognitiveTrace,
        experiment: Experiment,
        task_input: Dict[str, Any],
        raw_response: str,
    ) -> DimensionScore:
        steps = trace.reasoning_steps
        if not steps:
            return DimensionScore(
                dimension=self.dimension,
                score=0.0,
                rationale="No reasoning steps captured (reasoning may be disabled)",
                evaluator_name=self.name,
            )

        # Heuristic: longer chains with no dead ends score higher
        depth_score = min(1.0, len(steps) / 5)  # 5+ steps = full score
        avg_length = sum(len(s.content) for s in steps) / len(steps)
        length_score = min(1.0, avg_length / 200)  # 200 chars avg = full score
        score = (depth_score + length_score) / 2

        return DimensionScore(
            dimension=self.dimension,
            score=round(score, 3),
            rationale=f"{len(steps)} reasoning steps, avg {avg_length:.0f} chars/step",
            evidence=[f"Depth: {len(steps)}", f"Avg length: {avg_length:.0f}"],
            evaluator_name=self.name,
        )
