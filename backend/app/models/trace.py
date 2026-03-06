from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MemorySnapshot(BaseModel):
    timestamp_ms: int
    step_index: int
    memory_type: str  # working | episodic | semantic | reflective
    content: Any
    token_count: Optional[int] = None
    source: Optional[str] = None


class ReasoningStep(BaseModel):
    step_index: int
    title: Optional[str] = None
    content: str
    duration_ms: Optional[int] = None


class ToolInteraction(BaseModel):
    tool_name: str
    call_index: int
    input_args: Dict[str, Any] = Field(default_factory=dict)
    output: Any = None
    duration_ms: Optional[int] = None
    success: bool = True
    error: Optional[str] = None
    timestamp_ms: int


class ContextEvolutionEntry(BaseModel):
    step_index: int
    timestamp_ms: int
    token_count: int
    new_messages_count: int = 0
    delta_tokens: int = 0


class BehavioralObservation(BaseModel):
    timestamp_ms: int
    observation_type: str  # tool_retry | uncertainty_expressed | self_correction | ...
    description: str
    evidence: Optional[str] = None
    signal_strength: float = 1.0


class CognitiveTrace(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    experiment_id: str
    agno_session_id: str
    agno_trace_id: Optional[str] = None
    memory_snapshots: List[MemorySnapshot] = Field(default_factory=list)
    reasoning_steps: List[ReasoningStep] = Field(default_factory=list)
    tool_interactions: List[ToolInteraction] = Field(default_factory=list)
    context_evolution: List[ContextEvolutionEntry] = Field(default_factory=list)
    behavioral_observations: List[BehavioralObservation] = Field(default_factory=list)
    raw_events: List[Dict[str, Any]] = Field(default_factory=list)
    total_steps: int = 0
    total_tool_calls: int = 0
    peak_context_tokens: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
