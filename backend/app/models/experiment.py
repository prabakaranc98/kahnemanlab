from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ResearchDomain(str, Enum):
    MEMORY = "memory"
    REASONING = "reasoning"
    FEEDBACK_ADAPTATION = "feedback_adaptation"
    BELIEF = "belief"
    CAUSAL = "causal"
    COUNTERFACTUAL = "counterfactual"
    COORDINATION = "coordination"
    SOCIAL = "social"
    TOOL_USE = "tool_use"


class TraceSignal(str, Enum):
    CONTEXT_EVOLUTION = "context_evolution"
    MEMORY_SNAPSHOTS = "memory_snapshots"
    REASONING_STEPS = "reasoning_steps"
    TOOL_INTERACTIONS = "tool_interactions"
    BEHAVIORAL_OBSERVATIONS = "behavioral_observations"


class ModelConfig(BaseModel):
    provider: str = "openrouter"
    model_id: str = "anthropic/claude-3-5-sonnet"
    temperature: float = 0.7
    max_tokens: Optional[int] = None


class MemoryConfig(BaseModel):
    enable_session_memory: bool = True
    enable_agent_memory: bool = False
    enable_user_memories: bool = False
    num_history_runs: int = 3
    enable_session_summaries: bool = False


class AgentConfig(BaseModel):
    model: ModelConfig = Field(default_factory=ModelConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    enable_reasoning: bool = False
    enabled_tools: List[str] = Field(default_factory=list)
    system_prompt: Optional[str] = None
    instructions: Optional[List[str]] = None
    description: Optional[str] = None


class EvaluationCriteria(BaseModel):
    dimensions: List[str] = Field(default_factory=list)
    custom_rubric: Optional[str] = None
    use_llm_judge: bool = False


class Experiment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    hypothesis: str
    research_questions: List[str] = Field(default_factory=list)
    domain: ResearchDomain
    agent_config: AgentConfig = Field(default_factory=AgentConfig)
    dataset: List[Dict[str, Any]] = Field(default_factory=list)
    evaluation_criteria: EvaluationCriteria = Field(default_factory=EvaluationCriteria)
    trace_signals: List[TraceSignal] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ExperimentCreate(BaseModel):
    name: str
    hypothesis: str
    research_questions: List[str] = Field(default_factory=list)
    domain: ResearchDomain
    agent_config: AgentConfig = Field(default_factory=AgentConfig)
    dataset: List[Dict[str, Any]] = Field(default_factory=list)
    evaluation_criteria: EvaluationCriteria = Field(default_factory=EvaluationCriteria)
    trace_signals: List[TraceSignal] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)


class ExperimentUpdate(BaseModel):
    name: Optional[str] = None
    hypothesis: Optional[str] = None
    research_questions: Optional[List[str]] = None
    agent_config: Optional[AgentConfig] = None
    dataset: Optional[List[Dict[str, Any]]] = None
    evaluation_criteria: Optional[EvaluationCriteria] = None
    trace_signals: Optional[List[TraceSignal]] = None
    tags: Optional[List[str]] = None
