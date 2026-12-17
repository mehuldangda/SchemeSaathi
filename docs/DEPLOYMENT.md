# SchemeSaathi Deployment Guide

SchemeSaathi runs cleanly **locally without any paid services or deployment accounts**. If you later choose to host it publicly, review the verified free-tier resource constraints below before picking a provider.

## 1. Local Production-Style Run (Recommended for Demos & Viva)

1. Activate the virtual environment and copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
   Optionally add your `GEMINI_API_KEY` inside `.env`.
2. Seed SQLite and verify the FAISS vector store:
   ```powershell
   .venv\Scripts\python.exe -m app.backend.database.seed
   .venv\Scripts\python.exe -m app.ingestion.build_vector_index
   ```
3. Start FastAPI (Terminal 1):
   ```powershell
   .venv\Scripts\uvicorn.exe app.backend.main:app --host 127.0.0.1 --port 8000
   ```
4. Start Streamlit (Terminal 2):
   ```powershell
   .venv\Scripts\streamlit.exe run app/frontend/streamlit_app.py --server.port 8501
   ```

## 2. Hosting Options & Verified Free-Tier Constraints

Because SchemeSaathi loads PyTorch + `paraphrase-multilingual-MiniLM-L12-v2` (~470 MB weights, ~700–900 MB process RSS) and FAISS in the FastAPI backend:

| Provider | Free Tier Specs | Suitability for SchemeSaathi | Key Restrictions |
|---|---|---|---|
| **Hugging Face Spaces (CPU Basic)** | **16 GB RAM**, 2 vCPU, 50 GB ephemeral disk | **Best free option for the Backend / combined demo** | CPU-only inference; dynamic compute spaces may require account verification; disk is ephemeral unless committed to Space repo |
| **Streamlit Community Cloud** | **~690 MB to ~2.7 GB RAM**, up to 2 CPU cores | **Good for the Streamlit Frontend** | Apps sleep after 12 hours of inactivity; hitting the RAM ceiling crashes the app (`"gone over its resource limits"`) |
| **Render (Free Web Service)** | **512 MB RAM**, ~0.1 CPU | **Not recommended for local PyTorch embeddings** | 512 MB RAM will OOM-kill PyTorch + SentenceTransformers; spins down after 15 min inactivity (30–60s cold start) |

### Practical Free-Tier Split Deployment Pattern
1. Host the **FastAPI backend** (with `data/vector_store/` and `data/processed/schemesaathi.db` or startup seeding) on a **16 GB RAM Hugging Face Space** (or local/college server), setting `GEMINI_API_KEY` as a Space secret.
2. Host the lightweight **Streamlit frontend** (`app/frontend/streamlit_app.py`, which only uses `httpx`, `pandas`, and `streamlit`) on **Streamlit Community Cloud**, setting `BACKEND_URL` in Streamlit Secrets/Environment to your FastAPI URL.
