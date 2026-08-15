# day_project

Lightweight scaffold for historical timeline generation, ML, RAG, and GenAI integration.

Prerequisites (Windows):
- Python 3.10+ installed
- PowerShell (comes with Windows)

Quick start (PowerShell):

```powershell
# create virtualenv and activate
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# install deps
pip install -r requirements.txt
# create .env with Azure/OpenAI creds (see below)
# run example
python -m day_project.cli
```

Environment variables (use a `.env` file):
- `AZURE_OPENAI_ENDPOINT` - your Azure OpenAI endpoint
- `AZURE_OPENAI_KEY` - your Azure OpenAI key
- `OPENAI_API_KEY` - optional if using OpenAI
- `VECTOR_STORE_PATH` - optional path for local vector index
- `LLM_MODEL` - model name to use (e.g., `gpt-4o-mini` or Azure model id)

What's included:
- `day_project/generator.py` - timeline data generator (deterministic fallback + optional GenAI hook)
- `day_project/rag.py` - simple RAG pipeline using `sentence-transformers` + `hnswlib`
- `day_project/azure_integration.py` - secure placeholders for Azure OpenAI usage via env vars
- `day_project/agent.py` - starting point for an agent orchestrating retrieval + LLM
- `day_project/cli.py` - example CLI to generate the India Independence timeline and run a sample query

Security notes:
- Store secrets in a local `.env` not in source control.
- Use managed identities or Azure Key Vault for production secrets.

Next steps:
- Provision Azure OpenAI/Foundry resources and set env vars
- Add unit tests and CI workflow
- Extend RAG with a persistent vector DB (e.g., Azure Cognitive Search with vector support)

Docker (recommended):
1. Build and run with Docker Compose (uses Python 3.11 base image):

```powershell
docker compose build --progress=plain
docker compose up -d
```

2. The service will be available at `http://localhost:8000`.

Benefits of Docker:
- Reproducible environment (Python 3.11)
- No need to install host Python dependencies
- Easier deployment to Azure Container Instances / App Service / AKS

System check endpoint and CI
----------------------------

This project exposes a multi-section system audit at `/system-check` which runs deep checks (environment, API, RAG, agent, Azure env, Docker, CLI) and returns a structured JSON report.

Locally (Docker):

```powershell
docker compose build --progress=plain
docker compose up -d
curl http://127.0.0.1:8000/system-check
```

Locally (venv):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
python scripts/run_system_check.py
```

CI
--
A GitHub Actions workflow `System Check` is included at `.github/workflows/system-check.yml`. It starts the app, calls `/system-check`, and uploads `system-check.json` as an artifact on success.

