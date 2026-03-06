from __future__ import annotations

from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.engine import Engine

from app.db.tables import signals_table
from app.models.signal import CognitiveSignal


class SignalRepository:
    def __init__(self, engine: Engine):
        self._engine = engine

    def bulk_insert(self, signals: List[CognitiveSignal]) -> None:
        if not signals:
            return
        rows = [
            {
                "id": s.id,
                "run_id": s.run_id,
                "experiment_id": s.experiment_id,
                "domain": s.domain.value,
                "signal_type": s.signal_type.value,
                "step_index": s.step_index,
                "timestamp_ms": s.timestamp_ms,
                "value": s.value,
                "raw_value": s.raw_value,
                "evidence": s.evidence,
                "extractor": s.extractor,
                "confidence": s.confidence,
                "metadata": s.metadata,
                "created_at": s.created_at,
            }
            for s in signals
        ]
        with self._engine.begin() as conn:
            conn.execute(signals_table.insert(), rows)

    def list(
        self,
        run_id: Optional[str] = None,
        experiment_id: Optional[str] = None,
        domain: Optional[str] = None,
        signal_type: Optional[str] = None,
        limit: int = 500,
    ) -> List[CognitiveSignal]:
        with self._engine.connect() as conn:
            q = select(signals_table).order_by(signals_table.c.created_at.desc()).limit(limit)
            if run_id:
                q = q.where(signals_table.c.run_id == run_id)
            if experiment_id:
                q = q.where(signals_table.c.experiment_id == experiment_id)
            if domain:
                q = q.where(signals_table.c.domain == domain)
            if signal_type:
                q = q.where(signals_table.c.signal_type == signal_type)
            rows = conn.execute(q).fetchall()
        return [CognitiveSignal.model_validate(dict(r._mapping)) for r in rows]

    def get_series(
        self, experiment_id: str, signal_type: str
    ) -> List[dict]:
        """Time-series: one value per run for a given signal_type, ordered by run creation."""
        with self._engine.connect() as conn:
            q = (
                select(
                    signals_table.c.run_id,
                    signals_table.c.value,
                    signals_table.c.confidence,
                    signals_table.c.created_at,
                )
                .where(signals_table.c.experiment_id == experiment_id)
                .where(signals_table.c.signal_type == signal_type)
                .where(signals_table.c.step_index.is_(None))  # whole-run signals only
                .order_by(signals_table.c.created_at.asc())
            )
            rows = conn.execute(q).fetchall()
        return [dict(r._mapping) for r in rows]

    def aggregate(
        self, experiment_id: str, group_by: str = "domain"
    ) -> List[dict]:
        """Average signal value grouped by domain or signal_type."""
        group_col = (
            signals_table.c.domain if group_by == "domain" else signals_table.c.signal_type
        )
        with self._engine.connect() as conn:
            q = (
                select(group_col, func.avg(signals_table.c.value).label("avg_value"))
                .where(signals_table.c.experiment_id == experiment_id)
                .group_by(group_col)
            )
            rows = conn.execute(q).fetchall()
        return [dict(r._mapping) for r in rows]
