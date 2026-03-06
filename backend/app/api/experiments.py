import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_experiment_repo, get_run_repo, get_runner
from app.db.repositories.experiment_repo import ExperimentRepository
from app.db.repositories.run_repo import RunRepository
from app.models.experiment import Experiment, ExperimentCreate, ExperimentUpdate
from app.models.run import Run, RunCreate, RunStatus
from app.runner.experiment_runner import ExperimentRunner

router = APIRouter(tags=["experiments"])


@router.get("/", response_model=List[Experiment])
def list_experiments(
    domain: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    return repo.list(domain=domain, tag=tag)


@router.post("/", response_model=Experiment, status_code=201)
def create_experiment(
    data: ExperimentCreate,
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    return repo.create(data)


@router.get("/{experiment_id}", response_model=Experiment)
def get_experiment(
    experiment_id: str,
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    exp = repo.get(experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return exp


@router.put("/{experiment_id}", response_model=Experiment)
def update_experiment(
    experiment_id: str,
    data: ExperimentUpdate,
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    exp = repo.update(experiment_id, data)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return exp


@router.delete("/{experiment_id}", status_code=204)
def delete_experiment(
    experiment_id: str,
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    if not repo.delete(experiment_id):
        raise HTTPException(status_code=404, detail="Experiment not found")


@router.post("/{experiment_id}/clone", response_model=Experiment, status_code=201)
def clone_experiment(
    experiment_id: str,
    repo: ExperimentRepository = Depends(get_experiment_repo),
):
    original = repo.get(experiment_id)
    if not original:
        raise HTTPException(status_code=404, detail="Experiment not found")
    clone_data = ExperimentCreate(
        name=f"{original.name} (clone)",
        hypothesis=original.hypothesis,
        research_questions=original.research_questions,
        domain=original.domain,
        agent_config=original.agent_config,
        dataset=original.dataset,
        evaluation_criteria=original.evaluation_criteria,
        trace_signals=original.trace_signals,
        tags=original.tags,
    )
    return repo.create(clone_data)


@router.post("/{experiment_id}/runs", response_model=Run, status_code=202)
async def trigger_run(
    experiment_id: str,
    run_create: RunCreate,
    exp_repo: ExperimentRepository = Depends(get_experiment_repo),
    runner: ExperimentRunner = Depends(get_runner),
):
    experiment = exp_repo.get(experiment_id)
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if run_create.dataset_index >= len(experiment.dataset):
        raise HTTPException(status_code=400, detail="dataset_index out of range")

    run = runner.create_run(experiment, dataset_index=run_create.dataset_index)
    # Fire and forget — returns immediately
    asyncio.create_task(runner.execute_run(run.id, experiment))
    return run


@router.get("/{experiment_id}/runs", response_model=List[Run])
def list_experiment_runs(
    experiment_id: str,
    run_repo: RunRepository = Depends(get_run_repo),
):
    return run_repo.list(experiment_id=experiment_id)
