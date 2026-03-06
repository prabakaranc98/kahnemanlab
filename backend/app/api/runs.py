import asyncio
import json
from typing import AsyncGenerator, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.dependencies import get_run_repo
from app.db.repositories.run_repo import RunRepository
from app.models.run import Run, RunStatus
from app.runner import sse_bus

router = APIRouter(tags=["runs"])


@router.get("/", response_model=List[Run])
def list_runs(
    experiment_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    run_repo: RunRepository = Depends(get_run_repo),
):
    return run_repo.list(experiment_id=experiment_id, status=status, limit=limit)


@router.get("/{run_id}", response_model=Run)
def get_run(run_id: str, run_repo: RunRepository = Depends(get_run_repo)):
    run = run_repo.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.post("/{run_id}/cancel", status_code=204)
def cancel_run(run_id: str, run_repo: RunRepository = Depends(get_run_repo)):
    run = run_repo.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    if run.status not in (RunStatus.PENDING, RunStatus.RUNNING):
        raise HTTPException(status_code=400, detail="Run is not cancellable")
    run_repo.update_status(run_id, RunStatus.CANCELLED)


@router.get("/{run_id}/stream")
async def stream_run_events(run_id: str):
    """SSE endpoint — streams live Agno events for a running experiment."""

    async def generator() -> AsyncGenerator[str, None]:
        queue = sse_bus.get_queue(run_id)
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=30.0)
            except asyncio.TimeoutError:
                # Keep-alive comment
                yield ": keepalive\n\n"
                continue

            if event is None:
                yield "data: {\"__type\": \"RunStreamComplete\"}\n\n"
                break

            yield f"data: {json.dumps(event, default=str)}\n\n"

    return StreamingResponse(
        generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
