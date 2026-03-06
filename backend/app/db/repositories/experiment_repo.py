from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import delete, select, update
from sqlalchemy.engine import Engine

from app.db.tables import experiments_table
from app.models.experiment import Experiment, ExperimentCreate, ExperimentUpdate


class ExperimentRepository:
    def __init__(self, engine: Engine):
        self._engine = engine

    def create(self, data: ExperimentCreate) -> Experiment:
        exp = Experiment(**data.model_dump())
        with self._engine.begin() as conn:
            conn.execute(
                experiments_table.insert().values(
                    id=exp.id,
                    name=exp.name,
                    hypothesis=exp.hypothesis,
                    research_questions=exp.research_questions,
                    domain=exp.domain.value,
                    agent_config=exp.agent_config.model_dump(),
                    dataset=exp.dataset,
                    evaluation_criteria=exp.evaluation_criteria.model_dump(),
                    trace_signals=[s.value for s in exp.trace_signals],
                    tags=exp.tags,
                    created_at=exp.created_at,
                    updated_at=exp.updated_at,
                )
            )
        return exp

    def get(self, experiment_id: str) -> Optional[Experiment]:
        with self._engine.connect() as conn:
            row = conn.execute(
                select(experiments_table).where(experiments_table.c.id == experiment_id)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_model(row)

    def list(self, domain: Optional[str] = None, tag: Optional[str] = None) -> List[Experiment]:
        with self._engine.connect() as conn:
            q = select(experiments_table).order_by(experiments_table.c.created_at.desc())
            if domain:
                q = q.where(experiments_table.c.domain == domain)
            rows = conn.execute(q).fetchall()
        experiments = [self._row_to_model(r) for r in rows]
        if tag:
            experiments = [e for e in experiments if tag in e.tags]
        return experiments

    def update(self, experiment_id: str, data: ExperimentUpdate) -> Optional[Experiment]:
        values = {k: v for k, v in data.model_dump(exclude_none=True).items()}
        if "agent_config" in values:
            values["agent_config"] = data.agent_config.model_dump()
        if "evaluation_criteria" in values:
            values["evaluation_criteria"] = data.evaluation_criteria.model_dump()
        if "trace_signals" in values:
            values["trace_signals"] = [s.value for s in data.trace_signals]
        values["updated_at"] = datetime.utcnow()
        with self._engine.begin() as conn:
            conn.execute(
                update(experiments_table)
                .where(experiments_table.c.id == experiment_id)
                .values(**values)
            )
        return self.get(experiment_id)

    def delete(self, experiment_id: str) -> bool:
        with self._engine.begin() as conn:
            result = conn.execute(
                delete(experiments_table).where(experiments_table.c.id == experiment_id)
            )
        return result.rowcount > 0

    def _row_to_model(self, row) -> Experiment:
        d = dict(row._mapping)
        return Experiment.model_validate(d)
