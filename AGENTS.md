# Task Tracker — Agent Instructions

## Project summary

Task Tracker is a local FastAPI REST API with a static Kanban frontend. Tasks and activity entries are stored only in process memory; there is no database or persistence across application restarts. The frontend is mounted at `/frontend`.

Sources: `README.md`, `app/main.py`, `app/storage.py`, `frontend/index.html`.

## Tech stack

- Python, FastAPI, Pydantic, Uvicorn
- Static HTML/CSS/JavaScript frontend
- Pytest with FastAPI's test client
- In-memory Python dictionaries/lists for task and activity storage

Sources: `requirements.txt`, `requirements-ci.txt`, `app/main.py`, `app/models.py`, `app/storage.py`, `tests/`.

## Confirmed commands

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
uvicorn app.main:app --reload
```

Run the complete test suite:

```bash
pytest
```

Run a specific test module:

```bash
pytest tests/test_tasks.py
pytest tests/test_activity.py
pytest tests/test_search_filters.py
```

The application frontend is available at `http://localhost:8000/frontend`; API documentation is at `http://localhost:8000/docs`.

Sources: `README.md`, `requirements.txt`, `requirements-ci.txt`.

Commands for linting, formatting, type checking, CI, deployment, or a production server: **not confirmed**.

## Confirmed business rules

### Task model and validation

- Valid statuses are `ToDo`, `InProgress`, and `Done`.
- Valid priorities are `Low`, `Medium`, and `High`.
- New tasks default to status `ToDo`, priority `Medium`, an empty description, and no assignee.
- A title is required, stripped of surrounding whitespace, must not be blank, and must be at most 200 characters.
- Create and update payloads reject unknown fields.
- Updates are partial; an empty PATCH leaves a task unchanged.

Sources: `app/models.py`, `app/main.py`, `tests/test_tasks.py`.

### Status transitions

- Allowed transitions are `ToDo → InProgress`, `InProgress → Done`, and `Done → InProgress`.
- Sending the current status is allowed as a no-op.
- Other status transitions return HTTP 422.

Source: `app/business_rules.py`.

### Storage, activity, and filtering

- Tasks and activity entries exist only in in-memory module-level collections.
- Creating, updating, changing status, and deleting a task creates activity events as applicable.
- The global activity endpoint is newest first.
- Deleting a task preserves its existing activity in the global log, but that task's per-task activity endpoint returns 404.
- Task filters combine with AND logic. Status and priority are exact enum matches; assignee is case-insensitive exact matching; `q` is a case-insensitive substring search across title and description.

Sources: `app/storage.py`, `app/main.py`, `tests/test_activity.py`, `tests/test_search_filters.py`.

## Module 5 governance guardrails

- Treat work as grading and governance of AI-assisted coding, not feature development.
- Start with read-only inspection.
- Prefer edits in `docs/`.
- Make one bounded task per Codex task/thread.
- Do not change `app/` unless the user explicitly approves one specific minimal fix.
- Before answering a repository task, state the task understood, files planned for inspection, and whether an edit needs permission.
- Cite the actual repository files inspected for every repository-specific claim.
- If evidence is missing or uncertain, state **not confirmed**; do not invent findings.

## Security and safety

- Do not paste, reveal, or log secrets, tokens, credentials, or `.env` contents.
- Do not run destructive commands or overwrite unrelated user work.
- Do not assume deployment, authentication, database, CI, or security controls that are not evidenced in inspected files.
- Keep changes narrowly scoped and report precisely which file changed.
