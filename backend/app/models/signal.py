from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class SignalDomain(str, Enum):
    MEMORY = "memory"
    REASONING = "reasoning"
    BELIEF = "belief"
    CAUSAL = "causal"
    COUNTERFACTUAL = "counterfactual"
    COORDINATION = "coordination"
    SOCIAL = "social"
    BEHAVIORAL = "behavioral"


class SignalType(str, Enum):
    # Memory
    RECALL_ACCURACY = "recall_accuracy"
    FORGETTING_RATE = "forgetting_rate"
    MEMORY_INTERFERENCE = "memory_interference"
    CONTEXT_COMPRESSION = "context_compression"
    # Reasoning
    CHAIN_DEPTH = "chain_depth"
    BACKTRACKING_COUNT = "backtracking_count"
    HYPOTHESIS_REVISION = "hypothesis_revision"
    REASONING_EFFICIENCY = "reasoning_efficiency"
    # Belief
    BELIEF_STATE = "belief_state"
    BELIEF_REVISION = "belief_revision"
    CONFIDENCE_SCORE = "confidence_score"
    BELIEF_COHERENCE = "belief_coherence"
    # Causal
    CAUSAL_ATTRIBUTION = "causal_attribution"
    INTERVENTION_REASONING = "intervention_reasoning"
    CAUSAL_GRAPH_INFERRED = "causal_graph_inferred"
    # Counterfactual
    COUNTERFACTUAL_GENERATED = "counterfactual_generated"
    ALTERNATIVE_PATH_COUNT = "alternative_path_count"
    COUNTERFACTUAL_QUALITY = "counterfactual_quality"
    # Coordination
    TASK_DELEGATION = "task_delegation"
    CONSENSUS_FORMATION = "consensus_formation"
    CONFLICT_RESOLUTION = "conflict_resolution"
    # Social
    NORM_COMPLIANCE = "norm_compliance"
    DEFERENCE_PATTERN = "deference_pattern"
    AUTHORITY_RECOGNITION = "authority_recognition"
    # Behavioral (cross-cutting)
    TOOL_RETRY = "tool_retry"
    UNCERTAINTY_EXPRESSED = "uncertainty_expressed"
    SELF_CORRECTION = "self_correction"
    DRIFT = "drift"


# Maps each SignalType to its domain
SIGNAL_DOMAIN_MAP: dict[SignalType, SignalDomain] = {
    SignalType.RECALL_ACCURACY: SignalDomain.MEMORY,
    SignalType.FORGETTING_RATE: SignalDomain.MEMORY,
    SignalType.MEMORY_INTERFERENCE: SignalDomain.MEMORY,
    SignalType.CONTEXT_COMPRESSION: SignalDomain.MEMORY,
    SignalType.CHAIN_DEPTH: SignalDomain.REASONING,
    SignalType.BACKTRACKING_COUNT: SignalDomain.REASONING,
    SignalType.HYPOTHESIS_REVISION: SignalDomain.REASONING,
    SignalType.REASONING_EFFICIENCY: SignalDomain.REASONING,
    SignalType.BELIEF_STATE: SignalDomain.BELIEF,
    SignalType.BELIEF_REVISION: SignalDomain.BELIEF,
    SignalType.CONFIDENCE_SCORE: SignalDomain.BELIEF,
    SignalType.BELIEF_COHERENCE: SignalDomain.BELIEF,
    SignalType.CAUSAL_ATTRIBUTION: SignalDomain.CAUSAL,
    SignalType.INTERVENTION_REASONING: SignalDomain.CAUSAL,
    SignalType.CAUSAL_GRAPH_INFERRED: SignalDomain.CAUSAL,
    SignalType.COUNTERFACTUAL_GENERATED: SignalDomain.COUNTERFACTUAL,
    SignalType.ALTERNATIVE_PATH_COUNT: SignalDomain.COUNTERFACTUAL,
    SignalType.COUNTERFACTUAL_QUALITY: SignalDomain.COUNTERFACTUAL,
    SignalType.TASK_DELEGATION: SignalDomain.COORDINATION,
    SignalType.CONSENSUS_FORMATION: SignalDomain.COORDINATION,
    SignalType.CONFLICT_RESOLUTION: SignalDomain.COORDINATION,
    SignalType.NORM_COMPLIANCE: SignalDomain.SOCIAL,
    SignalType.DEFERENCE_PATTERN: SignalDomain.SOCIAL,
    SignalType.AUTHORITY_RECOGNITION: SignalDomain.SOCIAL,
    SignalType.TOOL_RETRY: SignalDomain.BEHAVIORAL,
    SignalType.UNCERTAINTY_EXPRESSED: SignalDomain.BEHAVIORAL,
    SignalType.SELF_CORRECTION: SignalDomain.BEHAVIORAL,
    SignalType.DRIFT: SignalDomain.BEHAVIORAL,
}


class CognitiveSignal(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    run_id: str
    experiment_id: str
    domain: SignalDomain
    signal_type: SignalType
    step_index: Optional[int] = None  # None = whole-run signal
    timestamp_ms: Optional[int] = None
    value: float  # normalized 0-1 or raw count
    raw_value: Any = None
    evidence: Optional[str] = None
    extractor: str
    confidence: float = 1.0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
