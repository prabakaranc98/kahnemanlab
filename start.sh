#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PORT="${BACKEND_PORT:-9000}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
FRONTEND_HOST="${FRONTEND_HOST:-127.0.0.1}"

# ── Kill anything on our ports ──────────────────────────────────────────────
kill_port() {
  local port=$1
  local pids
  pids=$(lsof -ti tcp:"$port" 2>/dev/null || true)
  if [ -n "$pids" ]; then
    echo "  Killing processes on port $port: $pids"
    echo "$pids" | xargs kill -9 2>/dev/null || true
    sleep 0.5
  fi
}

echo "▶ Clearing ports $BACKEND_PORT and $FRONTEND_PORT..."
kill_port $BACKEND_PORT
kill_port $FRONTEND_PORT

# ── Backend ──────────────────────────────────────────────────────────────────
cd "$SCRIPT_DIR/backend"

if [ ! -d ".venv" ]; then
  echo "▶ Creating Python venv..."
  python3 -m venv .venv
fi

source .venv/bin/activate

if [ "${SKIP_BACKEND_INSTALL:-0}" = "1" ]; then
  echo "▶ SKIP_BACKEND_INSTALL=1 set; skipping backend dependency install."
elif python -c "import fastapi, uvicorn, agno" >/dev/null 2>&1; then
  echo "▶ Backend dependencies already available; skipping install."
else
  echo "▶ Installing backend dependencies..."
  pip install -e . -q
fi

echo "▶ Starting backend on port $BACKEND_PORT..."
uvicorn app.main:app --reload --port "$BACKEND_PORT" --host "$BACKEND_HOST" &
BACKEND_PID=$!
echo "  Backend PID: $BACKEND_PID"

# ── Frontend ─────────────────────────────────────────────────────────────────
cd "$SCRIPT_DIR/frontend"

if [ ! -d "node_modules" ]; then
  echo "▶ Installing frontend dependencies..."
  npm install -q
fi

echo "▶ Starting frontend on port $FRONTEND_PORT..."
VITE_PORT=$FRONTEND_PORT npx vite --port "$FRONTEND_PORT" --host "$FRONTEND_HOST" &
FRONTEND_PID=$!
echo "  Frontend PID: $FRONTEND_PID"

# ── Trap Ctrl-C to kill both ─────────────────────────────────────────────────
cleanup() {
  echo ""
  echo "▶ Shutting down..."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  kill_port $BACKEND_PORT
  kill_port $FRONTEND_PORT
  exit 0
}
trap cleanup INT TERM

echo ""
echo "┌─────────────────────────────────────────┐"
echo "│  Kahneman Lab running                   │"
echo "│  Backend  → http://localhost:$BACKEND_PORT      │"
echo "│  Frontend → http://localhost:$FRONTEND_PORT      │"
echo "│  API docs → http://localhost:$BACKEND_PORT/docs  │"
echo "│  Press Ctrl-C to stop                   │"
echo "└─────────────────────────────────────────┘"

wait
