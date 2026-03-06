from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class DimensionScore(BaseModel):
    dimension: str
    score: float
    max_score: float = 1.0
    rationale: str = ""
    evidence: List[str] = Field(default_factory=list)
    evaluator_name: str


class EvaluationResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    experiment_id: str
    dimension_scores: List[DimensionScore] = Field(default_factory=list)
    overall_score: float = 0.0
    pass_fail: Optional[bool] = None
    evaluator_metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
