from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_trace_repo
from app.db.repositories.trace_repo import TraceRepository
from app.models.trace import CognitiveTrace

router = APIRouter(tags=["traces"])


@router.get("/{run_id}", response_model=CognitiveTrace)
def get_trace(run_id: str, trace_repo: TraceRepository = Depends(get_trace_repo)):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace


@router.get("/{run_id}/memory")
def get_memory_snapshots(run_id: str, trace_repo: TraceRepository = Depends(get_trace_repo)):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    # Group by memory_type
    grouped: dict = {}
    for snapshot in trace.memory_snapshots:
        grouped.setdefault(snapshot.memory_type, []).append(snapshot.model_dump())
    return grouped


@router.get("/{run_id}/reasoning")
def get_reasoning_steps(run_id: str, trace_repo: TraceRepository = Depends(get_trace_repo)):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.reasoning_steps


@router.get("/{run_id}/tools")
def get_tool_interactions(run_id: str, trace_repo: TraceRepository = Depends(get_trace_repo)):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.tool_interactions


@router.get("/{run_id}/behavior")
def get_behavioral_observations(run_id: str, trace_repo: TraceRepository = Depends(get_trace_repo)):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    return trace.behavioral_observations


@router.get("/{run_id}/events")
def get_raw_events(
    run_id: str,
    offset: int = 0,
    limit: int = 200,
    trace_repo: TraceRepository = Depends(get_trace_repo),
):
    trace = trace_repo.get_by_run(run_id)
    if not trace:
        raise HTTPException(status_code=404, detail="Trace not found")
    events = trace.raw_events[offset : offset + limit]
    return {"total": len(trace.raw_events), "offset": offset, "events": events}
