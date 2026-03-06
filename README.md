# Kahneman Lab

Empirical research platform for studying agent cognition (memory, reasoning, belief revision, causal/counterfactual behavior, social signals) with live run tracing and post-run signal analysis.

## Vision & Purpose

Kahneman Lab is a standalone research platform for empirical study of **LLM agent cognition**.
It is explicitly focused on scientific understanding and interpretability, not leaderboard-style performance optimization.

The core goal is to make agent behavior observable, testable, and comparable across controlled experimental settings.

## Research Dimensions

Kahneman Lab uses four interconnected analytical lenses:

1. **Cognitive Science**
   - Memory, reasoning, reflection, and counterfactual processing.
2. **Neuroscience-Style Analysis**
   - Internal state trajectories, latent dynamics, and potential phase transitions.
3. **Cybernetics & Control**
   - Feedback loops, error correction, stability, and goal-tracking behavior.
4. **Social & Behavioural Science**
   - Interaction patterns, bias signals, vulnerabilities, and emergent behaviors.

## Core Research Architecture

Each study follows a hypothesis-driven workflow:

`Hypothesis formulation -> Experiment design -> Agent selection -> Instrumentation -> Execution in isolated sandbox -> Analysis & inference -> Iteration`

## Sandboxed Execution

Every experiment run is isolated at the session level to prevent cross-contamination.
Each run captures a full trace of events, including reasoning/tool/memory activity, so analysis can be reproduced and audited.

## Component Stack

The system is designed as clean layers from UI to inference:

1. **Frontend Layer**
   - Experiment and analysis interfaces.
2. **Orchestration Layer**
   - Run lifecycle, asynchronous execution, and streaming event bus.
3. **Execution Layer**
   - Agent instantiation, model invocation, session isolation.
4. **Trace & Signal Layer**
   - Structured trace collection and signal extraction probes.
5. **Analysis Layer**
   - Aggregation, comparisons, trend analysis, and inference support.

## Example Research Questions

- How does memory degrade across long task horizons?
- How consistent is reasoning under prompt perturbations?
- What cybernetic control patterns emerge under feedback?
- Where do vulnerabilities appear (hallucination, uncertainty drift, failure loops)?
- Which emergent behaviors appear across repeated runs or domains?

## Implementation Philosophy

- **Reproducibility first:** deterministic experiment records, persisted traces, and explicit configs.
- **Modular design:** separable layers for orchestration, probes, and analysis.
- **Pragmatic interpretability:** prefer transparent signals/heuristics before opaque complexity.

## What This Project Does

Kahneman Lab lets you:

1. Define an **experiment** (hypothesis, domain, dataset prompts, agent config).
2. Trigger one or more **agent runs**.
3. Stream and persist **cognitive traces** (reasoning steps, memory snapshots, tool interactions, raw events).
4. Extract **cognitive signals** from traces (heuristic probes).
5. Explore run outcomes in a React dashboard (runs, traces, signals, analysis pages).

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy Core, SQLite, Pydantic, Agno, OpenRouter
- **Frontend:** React + TypeScript + Vite + React Query + Tailwind + Recharts
- **Storage:** single SQLite file (`storage/kahnemanlab.db`) for research tables (and Agno DB usage)

## Repository Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── agent/        # Agno agent factory + tool registry
│   │   ├── db/           # SQLAlchemy tables + repositories
│   │   ├── evaluation/   # Evaluation pipeline + evaluators
│   │   ├── runner/       # Run orchestration + event collection + SSE bus
│   │   └── signals/      # Signal pipeline + probes
│   └── pyproject.toml
├── frontend/
│   └── src/
│       ├── pages/        # Experiments, runs, traces, signals, analysis
│       ├── hooks/        # React Query hooks
│       └── lib/          # API client + shared types/utils
├── notebooks/            # Research notebooks
├── storage/              # SQLite DB files
└── start.sh              # One-command local startup
```

## Quick Start

### Prerequisites

- Python `3.11+`
- Node.js `18+` (or newer LTS)
- npm
- OpenRouter API key

### Environment

The backend reads `.env` in the **backend working directory**. Recommended setup:

```bash
cp .env.example backend/.env
```

Then edit `backend/.env` and set:

- `OPENROUTER_API_KEY`
- optional: `DB_PATH`, `DEFAULT_MODEL`, `FRONTEND_URL`, `LOG_LEVEL`

### Run Everything

```bash
chmod +x start.sh
./start.sh
```

This script:

- kills processes on ports `9000` and `5173`
- starts backend at `http://localhost:9000`
- starts frontend at `http://localhost:5173`
- exposes API docs at `http://localhost:9000/docs`

## Manual Run (Optional)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload --host 127.0.0.1 --port 9000
```

### Frontend

```bash
cd frontend
npm install
VITE_PORT=5173 npx vite --port 5173 --host 127.0.0.1
```

Frontend proxies `/api/*` to backend (default backend port `9000`).

## Core Runtime Flow

1. `POST /api/experiments` creates experiment metadata/config.
2. `POST /api/experiments/{id}/runs` creates a run and schedules async execution.
3. `ExperimentRunner`:
   - marks run `running`
   - builds agent via `AgentFactory`
   - streams Agno events
   - collects trace with `EventCollector`
   - publishes live events to SSE (`/api/runs/{run_id}/stream`)
   - stores run + trace
   - fires signal extraction + evaluation tasks
4. Signals are inserted into `klab_signals`.
5. Frontend pages query runs, traces, signals, and analysis endpoints.

## Data Model (Research Tables)

- `klab_experiments`
- `klab_runs`
- `klab_cognitive_traces`
- `klab_signals`
- `klab_evaluation_results` (table exists)

## API Surface (High-Level)

- **Experiments:** list/create/get/update/delete/clone, trigger run
- **Runs:** list/get/cancel, live SSE stream
- **Traces:** full trace + memory/reasoning/tools/behavior/raw-events slices
- **Signals:** list, series, aggregate
- **Analysis:** compare runs, experiment trends, signal matrix

Use `http://localhost:9000/docs` for full OpenAPI docs.

## Frontend Pages

- `/experiments` experiment list + quick create drawer
- `/experiments/:id` experiment detail + run history
- `/runs` and `/runs/:runId` run dashboard + live event feed
- `/traces/:runId` trace viewer tabs (reasoning, memory, tools, behavior, signals, raw)
- `/signals` signal browsing + aggregates
- `/analysis` cross-run trend and matrix views

## Current Limitations

- Evaluation results are computed in pipeline but not yet persisted/exposed in API.
- `RunCreate` includes override fields (`model_override`, `temperature_override`) not currently applied by run execution.
- Tool registry is currently empty (`backend/app/agent/tools.py`), so enabled tools have no effect until tools are registered.
- Coordination probes are scaffolded for future multi-agent work and currently return no signals.
- Run cancel sets DB status but does not hard-interrupt an already executing model call.
- No automated test suite is included yet.

## Security Notes

- Do not commit real API keys.
- `.env` and DB files are gitignored.
- If a key was ever committed elsewhere, rotate it immediately.
