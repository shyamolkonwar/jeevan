# Backend

FastAPI backend for the offline clinical triage MVP.

## Responsibilities

- accept symptom and vital inputs
- run deterministic red-flag checks
- call a local Gemma runtime through Ollama when enabled
- validate and sanitize triage output
- store local audit history in SQLite

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Environment

Create a `.env` file if needed:

```bash
APP_NAME=Offline Clinical Triage API
APP_ENV=development
ALLOW_MODEL_INFERENCE=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma4:4b
SQLITE_PATH=./data/triage.db
REQUEST_TIMEOUT_SECONDS=60
```

If Ollama or Gemma is unavailable, the API still returns a safe rule-based response with elevated uncertainty.
