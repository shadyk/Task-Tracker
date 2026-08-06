# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Tech Stack

- **Python 3.11**, FastAPI 0.115.5, Pydantic v2 (2.10.2), Uvicorn 0.32.1
- **Testing:** pytest 8.3.5, httpx 0.28.1, starlette TestClient
- **Frontend:** vanilla JavaScript, no build step (`frontend/index.html`)

## Run Commands

```bash
# Start the backend
uvicorn app.main:app --reload --port 8000

# Run all tests (course standard)
pytest -v

# Run a single test file
pytest tests/test_tasks.py -v

# Run a single test by name
pytest tests/test_tasks.py::test_create_task_valid_returns_201_with_full_body -v
```

## Architecture

**Backend (`app/`)**
- `main.py` — FastAPI app, all route definitions
- `models.py` — Pydantic v2 models: `TaskCreate`, `TaskUpdate`, `TaskResponse`, `ActivityEntry`
- `storage.py` — In-memory state: `_tasks` dict (UUID → TaskResponse) and `_log` list (ActivityEntry). `_reset()` is used only in tests via `conftest.py`.
- `business_rules.py` — Status transition validation (raises HTTP 422 on invalid transitions)

**Frontend (`frontend/`)**
- `index.html` — Single self-contained Kanban board served as a static mount at `/frontend`

**Tests (`tests/`)**
- `conftest.py` — `autouse` fixture calls `storage._reset()` before and after each test
- `test_tasks.py` — CRUD routes and status transition validation (19 tests)
- `test_activity.py` — Activity log events (22 tests)
- `test_search_filters.py` — Search and filter combinations (24 tests)

## Business Rules

**Task status values** (from `models.py`): `"ToDo"`, `"InProgress"`, `"Done"`

**Valid status transitions** (from `business_rules.py`):
- `ToDo → InProgress` ✓
- `InProgress → Done` ✓
- `Done → InProgress` ✓
- All other transitions raise HTTP 422. Same-status PATCH is allowed (no-op).

**Activity log event types:** `created`, `updated`, `status_changed`, `deleted`
- When a PATCH changes status plus other fields, only `status_changed` is logged (not `updated`).
- `GET /tasks/{id}/activity` returns 404 for deleted tasks even though their events remain in the global log.

**Filtering** (`storage.get_all_tasks`): `q` matches title or description substring (case-insensitive); `assignee` is exact match (case-insensitive); `status` and `priority` are enum-exact.

## CORS & UI Notes

CORS is restricted to `http://localhost:8000` and `http://127.0.0.1:8000` only (`app/main.py:18-24`). The frontend fetches the API on the same origin.

Swagger UI: `http://localhost:8000/docs` — Frontend: `http://localhost:8000/frontend` — Health: `GET /health`

## Do Not

- Do not add authentication or authorization.
- Do not replace in-memory storage with a database.
- Do not add deployment configuration (Docker, cloud, etc.).
- Do not make major UI changes to `frontend/index.html` without asking first.
