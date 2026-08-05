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
