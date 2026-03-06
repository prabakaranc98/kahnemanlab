from typing import List

from fastapi import APIRouter, Depends, Query

from app.dependencies import get_run_repo, get_signal_repo
from app.db.repositories.run_repo import RunRepository
from app.db.repositories.signal_repo import SignalRepository

router = APIRouter(tags=["analysis"])


@router.get("/compare")
def compare_runs(
    run_ids: str = Query(..., description="Comma-separated run IDs"),
    run_repo: RunRepository = Depends(get_run_repo),
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    """Side-by-side metrics for multiple runs."""
    ids = [r.strip() for r in run_ids.split(",") if r.strip()]
    result = []
    for run_id in ids:
        run = run_repo.get(run_id)
        if not run:
            continue
        signals = signal_repo.list(run_id=run_id, limit=1000)
        signal_map = {s.signal_type.value: s.value for s in signals}
        result.append(
            {
                "run_id": run_id,
                "experiment_id": run.experiment_id,
                "status": run.status.value,
                "duration_ms": run.duration_ms,
                "total_tokens": run.total_tokens,
                "signals": signal_map,
            }
        )
    return result


@router.get("/experiments/{experiment_id}/trends")
def experiment_trends(
    experiment_id: str,
    run_repo: RunRepository = Depends(get_run_repo),
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    """Token/latency/score trends over all runs of an experiment."""
    runs = run_repo.list(experiment_id=experiment_id, limit=200)
    return [
        {
            "run_id": r.id,
            "run_number": i + 1,
            "status": r.status.value,
            "duration_ms": r.duration_ms,
            "total_tokens": r.total_tokens,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for i, r in enumerate(reversed(runs))  # chronological order
    ]


@router.get("/experiments/{experiment_id}/eval-matrix")
def eval_matrix(
    experiment_id: str,
    run_repo: RunRepository = Depends(get_run_repo),
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    """Signal scores as matrix: runs × signal_types."""
    runs = run_repo.list(experiment_id=experiment_id, limit=200)
    matrix = []
    for run in reversed(runs):
        signals = signal_repo.list(run_id=run.id, limit=1000)
        row = {
            "run_id": run.id,
            "created_at": run.created_at.isoformat() if run.created_at else None,
        }
        for s in signals:
            row[s.signal_type.value] = round(s.value, 3)
        matrix.append(row)
    return matrix
