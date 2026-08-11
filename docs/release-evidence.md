# Release Evidence

## Baseline

- Branch: final-project

- Date: 2026-08-11

- Local app run command: `uvicorn app.main:app --reload` (README, "Run the Backend")

- /health result: `HTTP_STATUS:200` — `{"status":"ok","timestamp":"2026-08-11T13:10:22.368111+00:00"}`

- Frontend check: `GET /frontend` → `307` redirect → followed (`-L`) → `200` at `http://localhost:8000/frontend`

- Test command: `pytest -v`

- Test result: `66 passed in 0.13s`

## CI evidence

- Workflow file: `.github/workflows/ci.yml`

 - Latest run link: **https://github.com/shadyk/Task-Tracker/actions/runs/31177496393**

- Test command used by CI: `pytest -v` (`.github/workflows/ci.yml`, step "Run tests")

- Shortcut check: no continue-on-error / no || true / pytest is not skipped. Confirmed by reading `.github/workflows/ci.yml` — the workflow has a single `test` job with Checkout → Set up Python 3.11 → `pip install -r requirements-ci.txt` → `pytest -v`, no `continue-on-error:`, no `|| true`, and no `if:` condition skipping the test step.

## Docker evidence

- Build command: `docker build -t task-tracker .` — verified by running `docker build -t task-tracker:release-evidence .`, which completed successfully (image `task-tracker:release-evidence`, sha256:806580c8...)

- Run command: `docker run -p 8000:8000 task-tracker` — verified by running `docker run -d --name task-tracker-evidence -p 8001:8000 task-tracker:release-evidence` (port 8001 used only because port 8000 was already bound by a separately running `task-tracker` container on this machine; the run command itself is unchanged)

- /health check: `HTTP_STATUS:200` — `{"status":"ok","timestamp":"2026-08-11T13:12:56.965327+00:00"}`

- Non-root check, if implemented: Implemented. `docker exec task-tracker-evidence whoami` → `app` (matches `Dockerfile`'s `USER app`, non-root)

- No-baked-secrets check: `docker exec task-tracker-evidence sh -c "test -f /app/.env && echo FOUND || echo NOT_FOUND"` → `NOT_FOUND`. `.dockerignore` excludes `.env`, and only `app/` and `frontend/` are copied into the image (confirmed via `find /app -maxdepth 2` inside the running container).

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| README: "Current suite: 66 tests, all passing." | Ran `pytest -v` locally | Confirmed — 66 passed in 0.13s | None |
| Dockerfile creates and runs as a non-root user (`app`) | `docker exec task-tracker-evidence whoami` on the built image | Confirmed — output was `app` | None |
| `.dockerignore` keeps `.env` out of the built image | `docker exec` check for `/app/.env` inside the running container | Confirmed — `NOT_FOUND` | None |
