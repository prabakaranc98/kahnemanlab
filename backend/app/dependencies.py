"""
FastAPI dependency injection helpers.
Retrieves shared singletons stored on app.state.
"""
from fastapi import Request

from app.db.repositories.experiment_repo import ExperimentRepository
from app.db.repositories.run_repo import RunRepository
from app.db.repositories.signal_repo import SignalRepository
from app.db.repositories.trace_repo import TraceRepository
from app.runner.experiment_runner import ExperimentRunner


def get_experiment_repo(request: Request) -> ExperimentRepository:
    return request.app.state.experiment_repo


def get_run_repo(request: Request) -> RunRepository:
    return request.app.state.run_repo


def get_trace_repo(request: Request) -> TraceRepository:
    return request.app.state.trace_repo


def get_signal_repo(request: Request) -> SignalRepository:
    return request.app.state.signal_repo


def get_runner(request: Request) -> ExperimentRunner:
    return request.app.state.runner
