FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.cache/huggingface \
    HF_HUB_DISABLE_XET=1

WORKDIR /app

# Install runtime dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application code, config, manifest, and official PDFs (never .env)
COPY .streamlit/ .streamlit/
COPY app/ app/
COPY data/metadata/ data/metadata/
COPY data/raw_documents/ data/raw_documents/
COPY scripts/docker_entrypoint.sh scripts/docker_entrypoint.sh

RUN mkdir -p data/processed data/vector_store /app/.cache/huggingface \
    && chmod +x scripts/docker_entrypoint.sh \
    && python -m app.backend.database.seed

# Default single-container mode exposes Streamlit on $PORT (or 8501) and keeps FastAPI internal on 8000
EXPOSE 8501 8000

CMD ["./scripts/docker_entrypoint.sh"]
