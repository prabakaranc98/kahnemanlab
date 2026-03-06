"""
Kahneman Lab — FastAPI application entry point.

Lifespan sequence:
  1. Init SQLite (Agno tables via SqliteStorage + research tables via SQLAlchemy)
  2. Wire repositories
  3. Wire AgentFactory
  4. Wire SignalPipeline + EvaluationPipeline
  5. Wire ExperimentRunner
  6. Register API routers
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.database import get_engine, init_research_tables
from app.db.repositories.experiment_repo import ExperimentRepository
from app.db.repositories.run_repo import RunRepository
from app.db.repositories.signal_repo import SignalRepository
from app.db.repositories.trace_repo import TraceRepository
from app.agent.factory import AgentFactory
from app.evaluation.memory_eval import MemoryRecallEvaluator
from app.evaluation.reasoning_eval import ReasoningQualityEvaluator
from app.evaluation.pipeline import EvaluationPipeline
from app.runner.experiment_runner import ExperimentRunner
from app.signals.extractor import build_default_extractor
from app.signals.pipeline import SignalPipeline
from app.api import experiments, runs, traces, signals, analysis


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure storage directory exists
    Path(settings.DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    # Init Agno SQLite DB — creates Agno's native tables
    from agno.db.sqlite.sqlite import SqliteDb
    agno_db = SqliteDb(db_file=settings.DB_PATH)

    # Init Kahneman research tables in same DB file
    engine = get_engine(settings.DB_PATH)
    init_research_tables(settings.DB_PATH)

    # Repositories
    exp_repo = ExperimentRepository(engine)
    run_repo = RunRepository(engine)
    trace_repo = TraceRepository(engine)
    signal_repo = SignalRepository(engine)

    # Agent factory — passes the shared Agno DB
    factory = AgentFactory(agno_db=agno_db)

    # Signal pipeline
    extractor = build_default_extractor()
    signal_pipeline = SignalPipeline(extractor=extractor, signal_repo=signal_repo)

    # Evaluation pipeline
    eval_pipeline = EvaluationPipeline(
        evaluators=[MemoryRecallEvaluator(), ReasoningQualityEvaluator()],
        run_repo=run_repo,
    )

    # Experiment runner
    runner = ExperimentRunner(
        factory=factory,
        run_repo=run_repo,
        trace_repo=trace_repo,
        signal_pipeline=signal_pipeline,
        eval_pipeline=eval_pipeline,
    )

    # Store on app state for dependency injection
    app.state.experiment_repo = exp_repo
    app.state.run_repo = run_repo
    app.state.trace_repo = trace_repo
    app.state.signal_repo = signal_repo
    app.state.runner = runner

    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Kahneman Lab API",
        description="Empirical research platform for agent cognition",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL, "http://localhost:6666", "http://localhost:5173", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(experiments.router, prefix="/api/experiments")
    app.include_router(runs.router, prefix="/api/runs")
    app.include_router(traces.router, prefix="/api/traces")
    app.include_router(signals.router, prefix="/api/signals")
    app.include_router(analysis.router, prefix="/api/analysis")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "kahnemanlab"}

    return app


app = create_app()
