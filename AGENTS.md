# AGENTS.md

Repository guidance for coding agents working in this project.

## Project Summary

- This repo is an offline-first clinical triage MVP.
- Frontend: `Next.js` in `frontend/`.
- Backend: `FastAPI` in `backend/`.
- Model path: local Gemma via Ollama, with safe rule-engine fallback.
- Storage: local `SQLite` in `backend/data/triage.db`.
- Product boundary: triage support only, never diagnosis or prescribing.

## Existing Agent Rules

- No repo-local `.cursorrules` file was found.
- No repo-local `.cursor/rules/` directory was found.
- No repo-local `.github/copilot-instructions.md` file was found.
- If any of those are added later, merge their guidance into this file rather than conflicting with it.

## Repository Layout

```text
backend/   FastAPI API, schemas, services, SQLite access, protocol rules
frontend/  Next.js app router UI, local history page, API client
docs/      MVP blueprint and implementation documentation
```

Important files:

- `backend/app/main.py`
- `backend/app/api/routes/triage.py`
- `backend/app/services/triage_service.py`
- `backend/app/services/rules_service.py`
- `backend/app/services/validator_service.py`
- `backend/app/schemas/triage.py`
- `frontend/app/page.tsx`
- `frontend/app/history/page.tsx`
- `frontend/components/triage-shell.tsx`
- `frontend/components/triage-result-card.tsx`
- `frontend/lib/api.ts`
- `docker-compose.yml`

## Build, Run, and Verification Commands

Run commands from the relevant subdirectory unless noted otherwise.

### Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Backend Dev Server

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Backend Syntax / Import Check

```bash
cd backend
python3 -m compileall app
python3 -c "from app.main import app; print(app.title)"
```

### Backend Tests

Current backend tests are `pytest`-style, although `pytest` is not pinned in `backend/requirements.txt` yet.

Run all backend tests:

```bash
cd backend
python3 -m pytest app/tests -q
```

Run a single backend test file:

```bash
cd backend
python3 -m pytest app/tests/test_rules.py -q
```

Run one specific backend test function:

```bash
cd backend
python3 -m pytest app/tests/test_rules.py -q -k chest_pain
```

### Frontend Setup

```bash
cd frontend
npm install
```

### Frontend Dev Server

```bash
cd frontend
npm run dev
```

### Frontend Production Build

```bash
cd frontend
npm run build
```

### Frontend Type Check

`next build` already performs type validation for the current app, but an explicit TypeScript check can also be run:

```bash
cd frontend
npx tsc --noEmit
```

### Frontend Start After Build

```bash
cd frontend
npm run start
```

### Frontend Lint

`npm run lint` is present in `frontend/package.json`, but it currently triggers Next.js interactive ESLint setup because no ESLint config has been checked in yet.

Until ESLint is explicitly configured, treat `npm run build` as the primary frontend verification command.

Do not assume `flake8`, `black`, `mypy`, `make`, or a non-interactive ESLint setup exist here unless they are added later.

### Full Stack With Docker

```bash
docker compose up --build
```

Validate Docker Compose config:

```bash
docker compose config
```

Pull the Ollama Gemma model after the container is running:

```bash
docker compose exec ollama ollama pull gemma4:4b
```

## Architecture Notes

- Frontend submits structured intake payloads to `POST /api/triage`.
- Backend runs deterministic rules before or alongside model inference.
- Model output is validated and reconciled with the safer rule-based priority.
- Every assessment is stored locally for audit history.
- If Ollama is unavailable, the backend must still return a safe fallback response.

## Editing Priorities

1. Preserve safety boundaries.
2. Keep the request/response contract stable.
3. Prefer narrow, testable changes.
4. Do not add speculative abstractions.
5. Do not break Docker or offline execution.

## Behavioral Guidelines

These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### Think Before Coding

- State assumptions explicitly before implementing when they affect behavior.
- If multiple interpretations exist, surface them instead of silently choosing one.
- If a simpler solution exists, prefer it and say so.
- If something is unclear, inspect more context first; if still unclear, ask a focused question.

### Simplicity First

- Write the minimum code that solves the actual request.
- Do not add speculative abstraction, configurability, or extra features.
- Do not add error handling for impossible scenarios just to look complete.
- If the implementation feels too large for the request, simplify it.

### Surgical Changes

- Touch only what is required for the requested outcome.
- Do not refactor unrelated code.
- Match existing style even if you would normally structure it differently.
- Remove only unused code created by your own changes.
- Mention unrelated issues separately instead of cleaning them up opportunistically.

### Goal-Driven Execution

- Turn requests into verifiable goals before coding.
- For multi-step work, state a short plan with a verification check per step.
- Prefer test-aligned changes when modifying rules, validators, or API contracts.
- Verify after implementation; do not stop at code changes alone.

These guidelines are working if diffs stay focused, rewrites decrease, and clarification happens before mistakes rather than after them.

## Surgical Coding in This Repo

Use a surgical-coding approach for all non-trivial work in this repository.

Recommended pattern:

1. Read the relevant files first.
2. State assumptions and constraints.
3. Make the smallest change that satisfies the request.
4. Verify with the narrowest useful command.
5. Expand verification only if the change touches broader behavior.

Example plan format:

```text
1. Update backend rule logic -> verify: pytest for the affected rule file
2. Update schema or validator -> verify: backend syntax/import check
3. Update frontend contract usage -> verify: npm run build
```

Use this style especially when changing:

- `backend/app/services/rules_service.py`
- `backend/app/services/validator_service.py`
- `backend/app/schemas/triage.py`
- `frontend/types/triage.ts`
- `frontend/components/`

## Python Code Style

- Use Python 3.12-compatible syntax.
- Follow existing 4-space indentation.
- Prefer small, single-purpose functions.
- Use absolute imports from the `app` package, e.g. `from app.services...`.
- Keep module-level constants uppercase, e.g. `PRIORITY_ORDER`.
- Use `snake_case` for functions, variables, JSON field names, and file names.
- Use `PascalCase` for Pydantic models and enums.
- Prefer explicit return types on non-trivial functions.
- Keep route handlers thin; business logic belongs in `services/`.
- Keep validation rules in schemas or validator services, not in route handlers.
- Use Pydantic models as the source of truth for request/response shape.
- Prefer enums over free-form strings when values are bounded.
- Prefer safe fallbacks over raising uncaught exceptions in request paths.
- Catch exceptions only where you can degrade safely or recover meaningfully.
- Do not swallow errors silently unless fallback behavior is intentional and documented.
- Avoid side effects during import except for lightweight constant loading.
- If adding persistence, keep SQLite access centralized rather than scattering SQL across modules.

## FastAPI / Backend Conventions

- Add new endpoints under `backend/app/api/routes/`.
- Register routes in `backend/app/main.py`.
- Add or update schemas in `backend/app/schemas/triage.py` unless a new domain clearly warrants a separate schema module.
- Put model orchestration, rules, parsing, and auditing in `services/`.
- Keep clinical output bounded: triage priority, red flags, actions, uncertainty, data gaps.
- Never change the product from triage support into diagnosis generation.

## TypeScript / React / Next.js Style

- Use strict TypeScript-compatible patterns; do not introduce `any` unless unavoidable.
- Prefer exported interfaces and union types in `frontend/types/` for shared API contracts.
- Use `PascalCase` for React component names.
- Use `camelCase` for variables, functions, props, and local state.
- Keep API access in `frontend/lib/api.ts` or adjacent lib files, not scattered through many components.
- Keep pages focused on composition; keep interaction-heavy logic in components.
- Prefer controlled inputs for the clinical form.
- Preserve the current App Router structure under `frontend/app/`.
- Use the `@/` import alias instead of long relative import chains when possible.
- Do not introduce client components unless interactivity requires them.
- If a page can be static or server-rendered safely, keep it simple.
- Handle async failures with visible user-safe error states.

## CSS / UI Style

- Reuse existing CSS variables in `frontend/app/globals.css`.
- Match the current visual direction: warm clinical palette, serif-heavy typography, soft panels, clear urgency colors.
- Prefer descriptive kebab-case class names already used in the repo.
- Do not add Tailwind or a new styling system without an explicit request.
- Keep urgent or dangerous states visually obvious.
- Optimize for readability under stress, not novelty.

## Naming Conventions

- Backend JSON keys use `snake_case`.
- Frontend request/response types mirror backend JSON exactly.
- Use clear clinical names: `triage_priority`, `reasoning_summary`, `data_gaps`.
- Avoid vague names like `data`, `info`, `utils2`, or `helperFinal`.
- Name files after their primary responsibility.

## Error Handling Expectations

- Fail closed, not open: if something is uncertain, escalate or mark uncertainty higher.
- If model output is malformed, fall back to safe validated behavior.
- Do not return raw stack traces to the UI.
- Surface user-facing failures as concise operational messages.
- Preserve auditability when practical, especially for fallback paths.

## Testing Expectations

- Prefer adding or updating tests when changing rules, validators, or API contracts.
- For backend rule changes, start with a focused `pytest` case in `backend/app/tests/`.
- There are currently no formal frontend tests; if adding them, keep them small and targeted.
- After backend changes, at minimum run the relevant `pytest` command plus a syntax/import check.
- After frontend changes, at minimum run `npm run build`.
- After contract changes, verify frontend and backend still agree on payload shapes.
- For a single backend test, prefer `python3 -m pytest path/to/test_file.py -q -k test_name_fragment`.

## Docker Expectations

- Keep `docker-compose.yml`, `backend/Dockerfile`, and `frontend/Dockerfile` in sync with actual runtime behavior.
- Do not hardcode cloud-only dependencies into Docker flows.
- Preserve the backend volume for SQLite data and the Ollama volume for models.

## Domain Safety Rules

- Never present the app as a diagnostic tool.
- Never add prescribing or treatment-plan autonomy.
- Keep recommendation text action-oriented and bounded.
- When data is missing, uncertainty must increase rather than disappear.
- If deterministic rules are stricter than the model, the stricter result should win.

## When Making Changes

- Read the relevant file before editing.
- Keep diffs surgical.
- Update docs when setup or behavior changes.
- Do not remove safety language from the UI or prompts.
- Do not replace real local inference paths with mocked demo responses.

## Git Commit and Push Guidelines

Apply these when the project is inside a git repository.

### Logical Commits

- Split work into logical, self-contained commits.
- Each commit should represent one coherent change.
- Keep each commit in a working state when possible.
- Separate backend, frontend, docs, and Docker changes when they are independent.

Good examples in this repo:

- `fix(rules): escalate low-oxygen cases to emergency`
- `feat(frontend): add local assessment history page`
- `docs(readme): document Ollama fallback behavior`
- `chore(docker): wire frontend and backend containers`

Avoid vague messages like `wip`, `fix stuff`, or `update`.

### Commit Message Format

Use:

```text
<type>(<scope>): <short summary>
```

Types:

- `feat` for new features
- `fix` for bug fixes or safety corrections
- `refactor` for structure changes without behavior change
- `docs` for documentation only
- `test` for test-only changes
- `chore` for tooling, Docker, or dependency maintenance

Useful scopes:

- `backend`
- `frontend`
- `rules`
- `validator`
- `api`
- `docker`
- `docs`

### Reviewing and Staging Changes

Before committing:

```bash
git status
git diff
git diff --staged
```

Stage related changes together, for example:

```bash
git add backend/app/services/rules_service.py backend/app/tests/test_rules.py
git commit -m "fix(rules): escalate low-oxygen cases to emergency"
```

Or for a frontend-only change:

```bash
git add frontend/app/page.tsx frontend/components/triage-shell.tsx frontend/types/triage.ts
git commit -m "feat(frontend): improve intake and result flow"
```

### What Not to Commit

- `.env` files
- secrets or credentials
- local database contents from `backend/data/`
- model weights
- `node_modules/`
- `.next/`
- `docs/` folder files (do not commit documentation unless explicitly asked)
- temporary debug prints or throwaway scripts

### Safe Push Workflow

Before pushing:

```bash
git fetch origin
git status
git branch --show-current
```

Review the commits that will be pushed:

```bash
git log origin/$(git branch --show-current)..HEAD --oneline
```

If the branch has diverged, rebase before pushing:

```bash
git pull --rebase origin $(git branch --show-current)
```

Then push normally:

```bash
git push origin $(git branch --show-current)
```

### Git Safety Rules

- Never force push unless explicitly requested and the risk is understood.
- Never commit `.env`, patient-identifying data, or secrets.
- Never rewrite shared history unless explicitly requested.
- Do not use destructive git commands to discard user changes.
- If validation fails, fix the issue and make a normal follow-up commit instead of hiding it.
