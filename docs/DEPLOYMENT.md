# SchemeSaathi Deployment Guide

SchemeSaathi runs locally without paid accounts and supports Docker, Render, and a split Streamlit Community Cloud + public FastAPI backend deployment.

## Verified Resource Footprint

| Component | Measured Size / Memory |
|---|---|
| Official active PDFs (`data/raw_documents/`, 33 files) | `40,400.6 KB` (~39.5 MB) |
| FAISS vector store + metadata (`data/vector_store/`, 3 files) | `3,987.2 KB` (~3.9 MB) |
| SQLite database (`data/processed/schemesaathi.db`) | `136.0 KB` |
| SentenceTransformers (`paraphrase-multilingual-MiniLM-L12-v2`) + PyTorch in FastAPI | ~470 MB weights; ~700–900 MB process RSS |

Because FastAPI holds PyTorch + FAISS in memory (`>= 2 GB` RAM recommended), ultra-small `512 MB` PaaS free tiers are insufficient for the backend service. Note that Groq handles LLM inference remotely over HTTPS, so **only embeddings** use local PyTorch RAM.

---

## 1. Local Setup (Windows `run.bat` / PowerShell / Linux)

1. Copy `.env.example` to `.env` and set `GROQ_API_KEY` (get a key at `https://console.groq.com/keys`; leave blank to run non-LLM Discovery, Eligibility, Comparison, and raw FAISS Retrieval). Optional: set `GROQ_MODEL=openai/gpt-oss-120b`.
2. Double-click `run.bat` on Windows (or run `./scripts/run_local.ps1`), OR launch manually:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python -m app.backend.database.seed
   python -m app.ingestion.build_vector_index
   uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
   # In Terminal 2:
   streamlit run app/frontend/streamlit_app.py --server.port 8501
   ```

---

## 2. Docker & Docker Compose

- **Multi-container (`docker-compose.yml`):**
  ```bash
  docker compose up --build
  ```
  `backend` builds the Python 3.11 image, seeds SQLite, initializes FAISS inside a named volume if needed, passes `/health`, and serves `:8000`. `frontend` sets `BACKEND_URL=http://backend:8000` and serves `:8501`.
- **Single-container PaaS (`Dockerfile` + `scripts/docker_entrypoint.sh`):**
  Runs FastAPI on `127.0.0.1:${API_PORT:-8000}` and Streamlit on `0.0.0.0:${PORT:-8501}`. `.dockerignore` blocks `.env` and `.venv/` from images.

---

## 3. Render (`render.yaml`)

`render.yaml` deploys the Docker service (`plan: starter` recommended for 2 GB RAM; 512 MB Free tier will OOM PyTorch) with `healthCheckPath: /_stcore/health`:
- Required Secrets / Env Vars on Render:
  - `GROQ_API_KEY` (`sync: false` secret)
  - `GROQ_MODEL=openai/gpt-oss-120b`
  - `API_PORT=8000`
  - `CORS_ALLOWED_ORIGINS=https://<your-render-app>.onrender.com`

---

## 4. Streamlit Community Cloud + Separate FastAPI Backend

Streamlit Community Cloud hosts only the Python UI entrypoint (`app/frontend/streamlit_app.py`) and does not launch a separate Uvicorn backend automatically:
1. Deploy **FastAPI Backend** on a RAM-sufficient host (for free tier: **Hugging Face Spaces — CPU Basic, 16 GB RAM**) with `GROQ_API_KEY` and `GROQ_MODEL=openai/gpt-oss-120b` set cleanly in **Backend Space Secrets only**.
2. Deploy **Streamlit Frontend** on Streamlit Community Cloud pointing to `app/frontend/streamlit_app.py`. Add **ONLY** `BACKEND_URL` in Streamlit Secrets (`.streamlit/secrets.toml.example`)—never store `GROQ_API_KEY` in frontend secrets or send it in frontend HTTP headers.
3. Add your Streamlit Cloud URL (`https://<your-app>.streamlit.app`) to `CORS_ALLOWED_ORIGINS` on the backend.
