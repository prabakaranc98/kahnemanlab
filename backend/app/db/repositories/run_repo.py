from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import select, update
from sqlalchemy.engine import Engine

from app.db.tables import runs_table
from app.models.run import Run, RunStatus


class RunRepository:
    def __init__(self, engine: Engine):
        self._engine = engine

    def create(self, run: Run) -> Run:
        with self._engine.begin() as conn:
            conn.execute(
                runs_table.insert().values(
                    id=run.id,
                    experiment_id=run.experiment_id,
                    status=run.status.value,
                    agno_session_id=run.agno_session_id,
                    agent_config_snapshot=run.agent_config_snapshot,
                    dataset_index=run.dataset_index,
                    task_input=run.task_input,
                    total_tokens=run.total_tokens,
                    input_tokens=run.input_tokens,
                    output_tokens=run.output_tokens,
                    created_at=run.created_at,
                )
            )
        return run

    def get(self, run_id: str) -> Optional[Run]:
        with self._engine.connect() as conn:
            row = conn.execute(
                select(runs_table).where(runs_table.c.id == run_id)
            ).fetchone()
        return self._row_to_model(row) if row else None

    def list(
        self,
        experiment_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[Run]:
        with self._engine.connect() as conn:
            q = select(runs_table).order_by(runs_table.c.created_at.desc()).limit(limit)
            if experiment_id:
                q = q.where(runs_table.c.experiment_id == experiment_id)
            if status:
                q = q.where(runs_table.c.status == status)
            rows = conn.execute(q).fetchall()
        return [self._row_to_model(r) for r in rows]

    def update_status(
        self,
        run_id: str,
        status: RunStatus,
        started_at: Optional[datetime] = None,
        error_message: Optional[str] = None,
    ) -> None:
        values: dict = {"status": status.value}
        if started_at:
            values["started_at"] = started_at
        if error_message:
            values["error_message"] = error_message
        with self._engine.begin() as conn:
            conn.execute(
                update(runs_table).where(runs_table.c.id == run_id).values(**values)
            )

    def update_completion(
        self,
        run_id: str,
        raw_response: str,
        agno_run_id: Optional[str],
        total_tokens: int,
        input_tokens: int,
        output_tokens: int,
        duration_ms: int,
        completed_at: datetime,
        status: RunStatus = RunStatus.COMPLETED,
    ) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                update(runs_table)
                .where(runs_table.c.id == run_id)
                .values(
                    status=status.value,
                    raw_response=raw_response,
                    agno_run_id=agno_run_id,
                    total_tokens=total_tokens,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    duration_ms=duration_ms,
                    completed_at=completed_at,
                )
            )

    def _row_to_model(self, row) -> Run:
        return Run.model_validate(dict(row._mapping))
