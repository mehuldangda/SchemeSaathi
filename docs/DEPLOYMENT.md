# SchemeSaathi Deployment Guide

SchemeSaathi runs locally without paid accounts or external infrastructure and includes verified configurations for Docker, Render, and a Streamlit Community Cloud + Backend split topology.

## Resource & Storage Profile (Verified Locally)

| Component | Measured Size / Memory |
|---|---|
| Official active PDFs (`data/raw_documents/`, 33 PDFs) | `40,400.6 KB` (~39.5 MB) |
| FAISS vector store + metadata (`data/vector_store/`, 3 files) | `3,987.2 KB` (~3.9 MB) |
| SQLite database (`data/processed/schemesaathi.db`) | `136.0 KB` |
| SentenceTransformer model (`paraphrase-multilingual-MiniLM-L12-v2`) + PyTorch runtime | ~470 MB weights; ~700–900 MB process RSS |

Because FastAPI holds the embedding model and FAISS index in memory (`@lru_cache`), the backend should run on an environment with **>= 2 GB RAM** (1 GB minimum with swap; 512 MB containers will OOM).

---

## 1. Local Development Setup (Windows PowerShell / Linux)

```powershell
# 1. Create & activate Python 3.11 virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Linux/macOS: source .venv/bin/activate

# 2. Install pinned dependencies
pip install -r requirements.txt

# 3. Configure environment variables
Copy-Item .env.example .env    # Add GEMINI_API_KEY inside .env (optional for non-LLM features)

# 4. Seed SQLite & build/verify FAISS index
python -m app.backend.database.seed
python -m app.ingestion.build_vector_index

# 5. Terminal 1 — FastAPI Backend
uvicorn app.backend.main:app --host 127.0.0.1 --port 8000

# 6. Terminal 2 — Streamlit Frontend
streamlit run app/frontend/streamlit_app.py --server.port 8501
```

Open `http://127.0.0.1:8501` (Frontend) and `http://127.0.0.1:8000/docs` (Swagger UI).

---

## 2. Docker & Docker Compose

SchemeSaathi includes a multi-process `Dockerfile` (`scripts/docker_entrypoint.sh`) plus `docker-compose.yml` separating the `backend` and `frontend` services. Never bake `.env` or secrets into images (`.dockerignore` blocks `.env` and `.venv/`).

### Multi-container Local Stack (`docker-compose.yml`)
```bash
# Ensure .env exists locally (never committed)
docker compose up --build
```
- `backend` builds the image, seeds SQLite, initializes FAISS inside the `vector_store_data` volume if missing, exposes `:8000`, and defines a `/health` check.
- `frontend` sets `BACKEND_URL=http://backend:8000`, waits for `backend` health, and serves Streamlit on `:8501`.

### Single-Container PaaS Mode (`Dockerfile` + `scripts/docker_entrypoint.sh`)
Starts FastAPI on `127.0.0.1:${API_PORT:-8000}`, polls `/health`, and starts Streamlit on `0.0.0.0:${PORT:-8501}` with `BACKEND_URL=http://127.0.0.1:8000`.

---

## 3. Render (`render.yaml`)

`render.yaml` defines a Docker web service (`schemesaathi-app`, `plan: starter` recommended for >= 2 GB RAM, `healthCheckPath: /_stcore/health`).

- **Important Free-Tier Limitation:** Render's free web service tier provides **512 MB RAM**, which is insufficient for PyTorch + `paraphrase-multilingual-MiniLM-L12-v2` (~700–900 MB RSS) and causes OOM crashes, plus spins down after 15 minutes of inactivity. Use Render Starter (`2 GB RAM`) or the split Hugging Face Spaces + Streamlit Community Cloud topology below.
- **Required Render Environment Variables:**
  - `GEMINI_API_KEY` (Secret, `sync: false`)
  - `GEMINI_MODEL=gemini-3.5-flash-lite`
  - `API_PORT=8000`
  - `CORS_ALLOWED_ORIGINS=https://<your-render-app>.onrender.com`

---

## 4. Streamlit Community Cloud (Frontend) + Public FastAPI Host (Backend)

Streamlit Community Cloud runs a single Python entrypoint (`app/frontend/streamlit_app.py`) rather than managing a separate Uvicorn worker automatically. To host there:

1. **Deploy FastAPI Backend separately** (recommended free-tier option: **Hugging Face Spaces — CPU Basic, 16 GB RAM, 2 vCPU** with `GEMINI_API_KEY` in Space Secrets, serving `uvicorn app.backend.main:app --host 0.0.0.0 --port 7860`).
2. **Deploy Streamlit Frontend on Streamlit Community Cloud:**
   - **Repository / Branch:** `mehuldangda/SchemeSaathi` (`main`)
   - **Main file path:** `app/frontend/streamlit_app.py`
   - **Secrets (`.streamlit/secrets.toml` template in `.streamlit/secrets.toml.example`):**
     ```toml
     BACKEND_URL = "https://<your-backend-host>"
     ```
   - Set `CORS_ALLOWED_ORIGINS` on the backend to your Streamlit Cloud URL (`https://<your-app>.streamlit.app`).
   - Note: Streamlit Community Cloud sleeps inactive apps and enforces memory limits (~690 MB to ~2.7 GB), which the lightweight REST-only frontend easily stays within because PyTorch/FAISS live solely on the backend.
