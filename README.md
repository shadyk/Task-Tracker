# Task Tracker

A learning project REST API and Kanban frontend built with Python and FastAPI.
Storage: in-memory (no database). No authentication, no deployment required.

---

## Project Structure

```
task-tracker/
├── app/
│   ├── main.py             # FastAPI app, all routes
│   ├── models.py           # Pydantic models (Task, ActivityEntry)
│   ├── storage.py          # In-memory storage + activity log
│   └── business_rules.py   # Status transition validation
├── frontend/
│   └── index.html          # Kanban board UI (search, filters, activity log)
├── tests/
│   ├── conftest.py
│   ├── test_tasks.py
│   ├── test_activity.py
│   └── test_search_filters.py
├── docs/
│   └── mid course/         # ADRs, user stories, verification, prompt log
├── pytest.ini
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup

### 1. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows PowerShell**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create your local environment file

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

The default port is `8000`. Edit `.env` if you need a different one.

---

## Run the Backend

```bash
uvicorn app.main:app --reload
```

`--reload` restarts the server automatically on file save. Stop with `Ctrl + C`.

Confirm it is running:

```bash
curl -s http://localhost:8000/health | python3 -m json.tool
```

Expected response:

```json
{
  "status": "ok",
  "timestamp": "2026-08-05T10:00:00.000000+00:00"
}
```

---

## Open the Frontend

With the server running, open your browser and go to:

```
http://localhost:8000/frontend
```

The Kanban board loads immediately. From here you can:

- **Create** a task with the "New Task" button
- **Edit** a task by clicking Edit on any card
- **Move** a task by dragging it between columns
- **Search** by typing in the search box (matches title and description)
- **Filter** by assignee, status, or priority using the dropdowns
- **Clear** all active filters with the Clear button
- **View** the Activity Log panel at the bottom of the page

The interactive API docs (Swagger UI) are at:

```
http://localhost:8000/docs
```

---

## Run the Tests

Make sure the virtual environment is active, then:

```bash
pytest
```

Run a specific test file:

```bash
pytest tests/test_tasks.py
pytest tests/test_activity.py
pytest tests/test_search_filters.py
```

Run with verbose output to see every test name:

```bash
pytest -v
```

Current suite: **66 tests, all passing.**

| File | Tests | Coverage |
|---|---|---|
| `test_tasks.py` | 19 | CRUD routes, status transitions, validation |
| `test_activity.py` | 22 | Activity log — create, update, status change, delete events |
| `test_search_filters.py` | 24 | Free-text search, assignee filter, combined filters |
| `test_frontend_*.py` | 2 | Drag-and-drop and modal smoke tests |

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/tasks` | List tasks. Optional: `?q=`, `?assignee=`, `?status=`, `?priority=` |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks/{id}` | Get a single task |
| `PATCH` | `/tasks/{id}` | Update a task (partial) |
| `DELETE` | `/tasks/{id}` | Delete a task |
| `GET` | `/activity` | Full activity log, newest first |
| `GET` | `/tasks/{id}/activity` | Activity log for one task |
| `GET` | `/health` | Service status check |

---

## Documentation

All mid-course decisions and evidence are in `docs/mid course/`:

| File | Contents |
|---|---|
| `1.original stories.md` | First-draft user stories |
| `2.corrected stories.md` | Revised stories after review |
| `3.reviewd corrected stories.md` | Final approved stories |
| `4.ADR-002-midcourse-features.md` | Architecture decisions for both features |
| `5.verification.md` | Test results, browser checks, bug fix evidence |
| `6.prompt-log.md` | Every prompt and AI response, step by step |
| `7.reflection.md` | Personal reflection on AI-assisted development |

---

## Final Project
Branch reviewed: final-project

### What this submission demonstrates

- Existing Task Tracker app still runs inside the intended course scope.

- CI runs the pytest suite on push and/or pull request.

- Docker image builds and runs with /health returning 200.

- AI review, security, and ownership evidence is in docs/.

### How to run locally

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env            # Windows: Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Confirm it is running: `curl -s http://localhost:8000/health`
Frontend: `http://localhost:8000/frontend` — Swagger UI: `http://localhost:8000/docs`

### How to run tests

```bash
pytest -v
```

### How to run with Docker

```bash
docker build -t task-tracker .
docker run -p 8000:8000 task-tracker
curl -s http://localhost:8000/health
```

### Evidence files

- docs/release-evidence.md

- docs/final-ai-review.md

- docs/ai-playbook.md

### AI assistance summary

AI helped draft or review: CI , Docker, docs , security , debugging.

I verified the work by: tests , diff review , Docker , /health , manual scan.

One AI suggestion I rejected or corrected: AI's own security pass (`docs/3.Securiyt Findings.md`) flagged SEC-04 (CORS `allow_credentials` config) and SEC-05 (mutable Docker base-image tag / unpinned pip) as real findings. On review (`docs/4.security review.md`) I reclassified both as Noise — no auth or cookies exist for CORS credentials to affect, and no dependency/container scan or deployment requirement backed the supply-chain concern — so I did not treat them as required fixes.
