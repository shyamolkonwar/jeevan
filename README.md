# Offline Clinical Triage MVP

Offline Clinical Triage is a local-first clinical decision-support MVP for low-resource clinics. It helps frontline workers structure symptoms, review danger signs, and assign a safe triage priority even when connectivity is poor or absent.

This build uses:

- `Next.js` frontend for patient intake, results, and local history
- `FastAPI` backend for validation, rules, prompting, and audit logging
- `Gemma 4` through a local Ollama runtime when available
- `SQLite` for local assessment history

The system is intentionally bounded:

- it supports triage prioritization
- it does not diagnose
- it does not prescribe
- it escalates uncertainty instead of pretending confidence

## Repository structure

```text
backend/   FastAPI API, rule engine, audit log, Gemma integration
frontend/  Next.js app for intake and results
docs/      MVP and implementation documentation
```

## Core workflow

1. Enter patient complaint and available vitals in the frontend.
2. Frontend sends the case to the local backend.
3. Backend runs deterministic red-flag checks.
4. Backend calls local Gemma through Ollama if configured.
5. Backend validates the response and reconciles it with the safety rules.
6. Backend stores the case in local SQLite history.
7. Frontend shows triage priority, red flags, actions, uncertainty, and audit ID.

## Local development

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Optional backend environment file:

```bash
cp .env.example .env
```

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Frontend runs on `http://localhost:3000` and expects the backend on `http://localhost:8000` by default.

## Local Gemma runtime

The backend is wired for Ollama.

Example:

```bash
ollama pull gemma4:4b
ollama serve
```

If Ollama or Gemma is unavailable, the app still produces a safe rule-based triage result with higher uncertainty and records that the response came from `rule_engine_only`.

## Docker

Run the full stack with Docker:

```bash
docker compose up --build
```

This starts:

- frontend on `http://localhost:3000`
- backend on `http://localhost:8000`
- Ollama on `http://localhost:11434`

After Ollama starts, pull the Gemma model once:

```bash
docker compose exec ollama ollama pull gemma4:4b
```

If the model is not pulled yet, the backend still works in safe rule-engine fallback mode.

## Important files

- `backend/app/api/routes/triage.py`
- `backend/app/services/triage_service.py`
- `backend/app/services/rules_service.py`
- `backend/app/services/validator_service.py`
- `frontend/app/page.tsx`
- `frontend/components/triage-shell.tsx`
- `frontend/components/triage-result-card.tsx`
- `docs/Offline_Clinical_Triage_MVP_Blueprint.md`

## Documentation

- `docs/Offline_Clinical_Triage_Implementation_Guide_Gemma4.md`
- `docs/Offline_Clinical_Triage_MVP_Blueprint.md`

## Safety note

This repository is a hackathon MVP for clinical triage decision support. It is not a certified medical device and must not be presented as a diagnostic replacement for licensed clinical judgment.
