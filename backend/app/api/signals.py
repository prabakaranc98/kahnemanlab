from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from app.dependencies import get_signal_repo
from app.db.repositories.signal_repo import SignalRepository
from app.models.signal import CognitiveSignal

router = APIRouter(tags=["signals"])


@router.get("/", response_model=List[CognitiveSignal])
def list_signals(
    run_id: Optional[str] = Query(None),
    experiment_id: Optional[str] = Query(None),
    domain: Optional[str] = Query(None),
    signal_type: Optional[str] = Query(None),
    limit: int = Query(500, le=2000),
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    return signal_repo.list(
        run_id=run_id,
        experiment_id=experiment_id,
        domain=domain,
        signal_type=signal_type,
        limit=limit,
    )


@router.get("/series")
def get_signal_series(
    experiment_id: str,
    signal_type: str,
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    """Time-series: signal value over runs for trend analysis."""
    return signal_repo.get_series(experiment_id=experiment_id, signal_type=signal_type)


@router.get("/aggregate")
def aggregate_signals(
    experiment_id: str,
    group_by: str = Query("domain", pattern="^(domain|signal_type)$"),
    signal_repo: SignalRepository = Depends(get_signal_repo),
):
    """Average signal value grouped by domain or signal_type."""
    return signal_repo.aggregate(experiment_id=experiment_id, group_by=group_by)
