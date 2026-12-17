#!/usr/bin/env sh
set -eu

API_PORT="${API_PORT:-8000}"
FRONTEND_PORT="${PORT:-${FRONTEND_PORT:-8501}}"
export BACKEND_URL="${BACKEND_URL:-http://127.0.0.1:${API_PORT}}"

# Seed SQLite cleanly and build FAISS index if not already mounted/present
python -m app.backend.database.seed
if [ ! -f "data/vector_store/index.faiss" ] || [ ! -f "data/vector_store/chunks_metadata.json" ]; then
  echo "[SchemeSaathi] Building FAISS vector index from verified official PDFs..."
  python -m app.ingestion.build_vector_index
fi

# Start FastAPI backend internally
uvicorn app.backend.main:app --host 0.0.0.0 --port "${API_PORT}" &
BACKEND_PID=$!

cleanup() {
  echo "[SchemeSaathi] Stopping services..."
  kill "${BACKEND_PID}" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

# Wait up to 30s for backend health check
i=0
until python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:${API_PORT}/health', timeout=2)" 2>/dev/null; do
  i=$((i + 1))
  if [ "${i}" -ge 30 ]; then
    echo "[SchemeSaathi] ERROR: FastAPI backend failed to start."
    exit 1
  fi
  sleep 1
done

echo "[SchemeSaathi] FastAPI healthy on :${API_PORT}; starting Streamlit on :${FRONTEND_PORT}..."
exec streamlit run app/frontend/streamlit_app.py \
  --server.address 0.0.0.0 \
  --server.port "${FRONTEND_PORT}" \
  --server.headless true
