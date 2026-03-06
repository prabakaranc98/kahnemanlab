from __future__ import annotations

from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.engine import Engine

from app.db.tables import cognitive_traces_table
from app.models.trace import CognitiveTrace


class TraceRepository:
    def __init__(self, engine: Engine):
        self._engine = engine

    def upsert(self, trace: CognitiveTrace) -> CognitiveTrace:
        existing = self.get_by_run(trace.run_id)
        with self._engine.begin() as conn:
            if existing:
                conn.execute(
                    update(cognitive_traces_table)
                    .where(cognitive_traces_table.c.run_id == trace.run_id)
                    .values(**self._to_row(trace))
                )
            else:
                conn.execute(
                    cognitive_traces_table.insert().values(
                        id=trace.id, **self._to_row(trace)
                    )
                )
        return trace

    def get_by_run(self, run_id: str) -> Optional[CognitiveTrace]:
        with self._engine.connect() as conn:
            row = conn.execute(
                select(cognitive_traces_table).where(
                    cognitive_traces_table.c.run_id == run_id
                )
            ).fetchone()
        return self._row_to_model(row) if row else None

    def _to_row(self, trace: CognitiveTrace) -> dict:
        return {
            "run_id": trace.run_id,
            "experiment_id": trace.experiment_id,
            "agno_session_id": trace.agno_session_id,
            "agno_trace_id": trace.agno_trace_id,
            "memory_snapshots": [s.model_dump() for s in trace.memory_snapshots],
            "reasoning_steps": [s.model_dump() for s in trace.reasoning_steps],
            "tool_interactions": [t.model_dump() for t in trace.tool_interactions],
            "context_evolution": [e.model_dump() for e in trace.context_evolution],
            "behavioral_observations": [o.model_dump() for o in trace.behavioral_observations],
            "raw_events": trace.raw_events,
            "total_steps": trace.total_steps,
            "total_tool_calls": trace.total_tool_calls,
            "peak_context_tokens": trace.peak_context_tokens,
            "created_at": trace.created_at,
        }

    def _row_to_model(self, row) -> CognitiveTrace:
        return CognitiveTrace.model_validate(dict(row._mapping))
