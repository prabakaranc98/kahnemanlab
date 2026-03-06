from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Run(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    experiment_id: str
    status: RunStatus = RunStatus.PENDING
    agno_session_id: str
    agno_run_id: Optional[str] = None
    agent_config_snapshot: Dict[str, Any] = Field(default_factory=dict)
    dataset_index: int = 0
    task_input: Dict[str, Any] = Field(default_factory=dict)
    raw_response: Optional[str] = None
    error_message: Optional[str] = None
    total_tokens: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class RunCreate(BaseModel):
    experiment_id: str
    dataset_index: int = 0
    model_override: Optional[str] = None
    temperature_override: Optional[float] = None
