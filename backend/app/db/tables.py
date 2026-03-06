"""
SQLAlchemy Core table definitions for Kahneman Lab research tables.
Agno's native tables (sessions, memories, traces, spans) are auto-created
by SqliteDb.create() — we define only our klab_* tables here.
"""
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    Text,
)
from sqlalchemy.dialects.sqlite import JSON

metadata = MetaData()

experiments_table = Table(
    "klab_experiments",
    metadata,
    Column("id", String, primary_key=True),
    Column("name", String, nullable=False),
    Column("hypothesis", Text, nullable=False),
    Column("research_questions", JSON),
    Column("domain", String, nullable=False),
    Column("agent_config", JSON),
    Column("dataset", JSON),
    Column("evaluation_criteria", JSON),
    Column("trace_signals", JSON),
    Column("tags", JSON),
    Column("created_at", DateTime),
    Column("updated_at", DateTime),
)

runs_table = Table(
    "klab_runs",
    metadata,
    Column("id", String, primary_key=True),
    Column("experiment_id", String, nullable=False),
    Column("status", String, nullable=False, default="pending"),
    Column("agno_session_id", String, nullable=False, unique=True),
    Column("agno_run_id", String),
    Column("agent_config_snapshot", JSON),
    Column("dataset_index", Integer, default=0),
    Column("task_input", JSON),
    Column("raw_response", Text),
    Column("error_message", Text),
    Column("total_tokens", Integer, default=0),
    Column("input_tokens", Integer, default=0),
    Column("output_tokens", Integer, default=0),
    Column("duration_ms", Integer),
    Column("started_at", DateTime),
    Column("completed_at", DateTime),
    Column("created_at", DateTime),
)

cognitive_traces_table = Table(
    "klab_cognitive_traces",
    metadata,
    Column("id", String, primary_key=True),
    Column("run_id", String, nullable=False, unique=True),
    Column("experiment_id", String, nullable=False),
    Column("agno_session_id", String, nullable=False),
    Column("agno_trace_id", String),
    Column("memory_snapshots", JSON),
    Column("reasoning_steps", JSON),
    Column("tool_interactions", JSON),
    Column("context_evolution", JSON),
    Column("behavioral_observations", JSON),
    Column("raw_events", JSON),
    Column("total_steps", Integer, default=0),
    Column("total_tool_calls", Integer, default=0),
    Column("peak_context_tokens", Integer, default=0),
    Column("created_at", DateTime),
)

signals_table = Table(
    "klab_signals",
    metadata,
    Column("id", String, primary_key=True),
    Column("run_id", String, nullable=False),
    Column("experiment_id", String, nullable=False),
    Column("domain", String, nullable=False),
    Column("signal_type", String, nullable=False),
    Column("step_index", Integer),
    Column("timestamp_ms", Integer),
    Column("value", Float, nullable=False),
    Column("raw_value", JSON),
    Column("evidence", Text),
    Column("extractor", String, nullable=False),
    Column("confidence", Float, default=1.0),
    Column("metadata", JSON),
    Column("created_at", DateTime),
)

evaluation_results_table = Table(
    "klab_evaluation_results",
    metadata,
    Column("id", String, primary_key=True),
    Column("run_id", String, nullable=False),
    Column("experiment_id", String, nullable=False),
    Column("dimension_scores", JSON),
    Column("overall_score", Float, nullable=False),
    Column("pass_fail", Boolean),
    Column("evaluator_metadata", JSON),
    Column("created_at", DateTime),
)

# Indexes for analytics queries
Index("idx_signals_run", signals_table.c.run_id)
Index("idx_signals_experiment_type", signals_table.c.experiment_id, signals_table.c.signal_type)
Index("idx_runs_experiment", runs_table.c.experiment_id)
Index("idx_runs_status", runs_table.c.status)
