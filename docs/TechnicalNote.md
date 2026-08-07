# Technical Decision Note: In-Memory Task Storage

**Status:** Draft
**Module:** 4 — Task Tracker
**Scope:** Storage strategy for task and activity-log data only. Does not cover auth, deployment, or containerization decisions, which are separate concerns.

---

## 1. Context

The Task Tracker is a course project exposing a FastAPI backend (`app/main.py`) for CRUD operations on tasks, plus an activity log, consumed by a static Kanban frontend and Swagger UI.

CLAUDE.md states the storage approach directly under "Do Not": *"Do not replace in-memory storage with a database."* This is treated here as a given constraint for this module, not something this note is proposing to change.

README.md currently documents the app as: *"Storage: in-memory (no database). No authentication, no deployment required."* This is worth flagging: an earlier revision of README.md (Module 1, `git log` confirms) instead read *"Storage: JSON file on disk."* [VERIFY] — the current README doesn't explain when or why the switch from file-backed to in-memory storage happened; that rationale isn't captured in any of the files reviewed for this note.

Separately, a `Dockerfile` and `.github/workflows/ci.yml` now exist in the repo, even though CLAUDE.md's "Do Not" list also says *"Do not add deployment configuration (Docker, cloud, etc.)"* and README says "no deployment required." [VERIFY] — whether Docker/CI are in scope for Module 4 is unresolved and is called out again in Open Questions, since it directly affects how much the in-memory-storage limitation actually matters in practice.

None of the files reviewed for this note (`app/main.py`, `app/models.py`) show a persistence layer, connection pooling, or file I/O — `app/main.py` only imports and calls into a `storage` module, with no database driver, ORM, or file-handling imports anywhere in the route layer.

## 2. Decision

Task and activity-log data is stored entirely in server process memory for the lifetime of the running process. There is no database, no file-backed persistence, and no external storage service. When the process stops or restarts, all data is lost. This applies identically whether the app is run directly via `uvicorn` (per README/CLAUDE.md run commands) or inside the Docker container defined in `Dockerfile`, since the container has no volume mount for persistent state.

## 3. Alternatives Considered

- **JSON file on disk** — this was the actual approach in Module 1, per README.md's git history (*"Storage: JSON file on disk"*). It was replaced by in-memory storage at some point before this module; the specific reasoning for the switch is not documented in any reviewed file. [VERIFY]
- **SQLite / relational database** — explicitly ruled out by CLAUDE.md's "Do Not" constraint (*"Do not replace in-memory storage with a database"*), so not evaluated as a live option for this module.
- **External managed store (Redis, hosted DB, etc.)** — not evaluated; would also conflict with README's "no deployment required" framing and CLAUDE.md's Docker/deployment constraint.

## 4. Trade-offs

DRAFT - REWRITE IN MY OWN WORDS

- Zero setup cost: no schema migrations, no connection strings, no `.env` database config beyond what `.env.example` already covers [VERIFY — didn't inspect `.env.example` contents for this note].
- Every restart (including a Docker container restart via `docker run`, or `uvicorn --reload` picking up a file change) wipes all tasks and activity history. Nothing in `Dockerfile` or `.github/workflows/ci.yml` mitigates this — there's no volume, no seed data step.
- Test isolation is presumably easy (CLAUDE.md mentions a `_reset()` helper used by `conftest.py`), but that's inferred from CLAUDE.md's description, not verified directly against `app/storage.py` in this note. [VERIFY]
- CI (`.github/workflows/ci.yml`) runs `pytest -v` against a fresh process each run, so in-memory storage introduces no CI-specific risk — there's no shared state to leak between CI runs.
- Multi-instance or multi-worker deployment would silently diverge (each worker has its own memory), but this is moot today since README states no deployment is intended.

## 5. Consequences

- Any data entered through the frontend or API is ephemeral by design; this must stay clearly communicated to anyone evaluating the app (README already does this in its opening line).
- The activity log (`GET /activity`, `GET /tasks/{id}/activity` in `app/main.py`) is only as durable as the task data itself — a restart clears both together, so there's no scenario where activity history outlives the tasks it describes.
- Load testing, demo persistence across sessions, or grading workflows that expect data to survive a server restart will not work as-is.
- *I would do this differently by...* [PLACEHOLDER — fill in your own reasoning, e.g. whether a file-backed store would have been worth the complexity for this module's goals]

## 6. Open Questions

DRAFT - REWRITE IN MY OWN WORDS

- Why did the project move from Module 1's JSON-file storage to in-memory storage? No file reviewed here documents that decision. [VERIFY]
- Is the Dockerfile/CI addition actually in scope for Module 4, given CLAUDE.md's own "Do not add deployment configuration" line? This affects whether "no deployment required" in README is still accurate.
- Should README be updated to explicitly state that data does not survive a container restart, now that a Dockerfile exists and running the app in a container is a realistic path?
- Is there a course requirement (rubric, ADR template, instructor note) that already answers why in-memory storage was chosen over the earlier file-based approach? Worth checking before finalizing this note.