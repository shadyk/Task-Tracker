from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import storage
from app.models import ActivityEntry, TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate
from app.business_rules import validate_status_transition

app = FastAPI(
    title="Task Tracker API",
    description="Module 1 — local development skeleton.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/frontend", StaticFiles(directory=frontend_dir, html=True), name="frontend")


@app.get("/tasks", response_model=list[TaskResponse], tags=["tasks"])
def list_tasks(
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee: str | None = None,
    q: str | None = None,
) -> list[TaskResponse]:
    """List tasks, optionally filtered by status, priority, assignee, and/or search text.

    All filters are optional and combine with AND logic when more than
    one is supplied. Filtering is delegated to ``storage.get_all_tasks``.

    Args:
        status: Exact-match filter on task status.
        priority: Exact-match filter on task priority.
        assignee: Case-insensitive exact match against the task's
            assignee.
        q: Case-insensitive substring match against the task's title or
            description.

    Returns:
        list[TaskResponse]: Tasks matching all supplied filters, in
        storage iteration order (no explicit sort applied).

    Raises:
        None directly. FastAPI returns 422 automatically if a query
        parameter fails to parse as its declared enum type, before this
        handler runs.

    Example:
        GET /tasks?status=ToDo&priority=High&q=urgent
    """
    return storage.get_all_tasks(status=status, priority=priority, assignee=assignee, q=q)


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate) -> TaskResponse:
    """Create a new task and record a "created" activity event.

    Args:
        payload: Task fields to create, validated against
            ``TaskCreate`` (title required, stripped, non-blank, at
            most 200 characters; unknown fields rejected since
            ``model_config = ConfigDict(extra="forbid")``).

    Returns:
        TaskResponse: The newly created task, including its generated
        ``id`` and ``created_at``/``updated_at`` timestamps.

    Raises:
        None directly. FastAPI/Pydantic returns 422 automatically if
        ``payload`` fails ``TaskCreate`` validation, before this
        handler runs.

    Example:
        POST /tasks {"title": "Write docs", "priority": "High"}
        -> 201 Created
    """
    return storage.add_task(payload)


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: str) -> TaskResponse:
    """Retrieve a single task by its id.

    Args:
        task_id: The task's UUID string, as returned by ``create_task``.

    Returns:
        TaskResponse: The matching task.

    Raises:
        HTTPException: 404 if no task with ``task_id`` exists.

    Example:
        GET /tasks/3fa85f64-5717-4562-b3fc-2c963f66afa6
    """
    task = storage.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task(task_id: str, payload: TaskUpdate) -> TaskResponse:
    """Partially update a task, validating the status transition if status changes.

    Only fields explicitly set on ``payload`` are applied
    (``storage.update_task`` uses ``model_dump(exclude_unset=True)``);
    an empty payload is a no-op that returns the task unchanged. If
    ``payload.status`` is set, the transition from the task's current
    status is checked via ``validate_status_transition`` before the
    update is applied. A same-status PATCH is allowed as a no-op.

    Args:
        task_id: The task's UUID string.
        payload: Fields to update; unset fields are left unchanged.
            Unknown fields are rejected (``extra="forbid"``).

    Returns:
        TaskResponse: The task after the update is applied.

    Raises:
        HTTPException: 404 if no task with ``task_id`` exists.
        HTTPException: 422 if ``payload.status`` is set and the
            transition from the task's current status is not one of
            the allowed transitions in
            ``business_rules.VALID_TRANSITIONS``.

    Example:
        PATCH /tasks/{task_id} {"status": "InProgress"}
    """
    if payload.status is not None:
        existing = storage.get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(
                status_code=404,
                detail=f"Task with id {task_id} not found",
            )
        validate_status_transition(existing.status, payload.status)

    updated = storage.update_task(task_id, payload)
    if updated is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: str) -> None:
    """Delete a task and record a "deleted" activity event.

    The task's past activity events are preserved in the global log
    after deletion, but ``get_task_activity`` returns 404 for a deleted
    task's id.

    Args:
        task_id: The task's UUID string.

    Returns:
        None. Responds with 204 No Content on success.

    Raises:
        HTTPException: 404 if no task with ``task_id`` exists.

    Example:
        DELETE /tasks/3fa85f64-5717-4562-b3fc-2c963f66afa6
        -> 204 No Content
    """
    deleted = storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )


@app.get("/activity", response_model=list[ActivityEntry], tags=["activity"])
def list_activity() -> list[ActivityEntry]:
    """Return all activity log events across all tasks, newest first.

    Returns:
        list[ActivityEntry]: Every logged event (created, updated,
        status_changed, deleted), sorted by timestamp descending.

    Raises:
        None.

    Example:
        GET /activity
    """
    return storage.get_activity_log()


@app.get("/tasks/{task_id}/activity", response_model=list[ActivityEntry], tags=["activity"])
def get_task_activity(task_id: str) -> list[ActivityEntry]:
    """Return activity log events for a single task, newest first.

    Args:
        task_id: The task's UUID string.

    Returns:
        list[ActivityEntry]: Events for this task, sorted by timestamp
        descending.

    Raises:
        HTTPException: 404 if ``task_id`` does not currently exist in
            storage -- this includes tasks that were deleted, even
            though their past events remain in the global log.

    Example:
        GET /tasks/3fa85f64-5717-4562-b3fc-2c963f66afa6/activity
    """
    if storage.get_task_by_id(task_id) is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with id {task_id} not found",
        )
    return storage.get_activity_by_task(task_id)


@app.get("/health", tags=["meta"])
def health_check() -> dict:
    """Report service liveness and the current UTC time.

    Returns:
        dict: ``{"status": "ok", "timestamp": <ISO-8601 UTC timestamp>}``.

    Raises:
        None.

    Example:
        GET /health
        -> {"status": "ok", "timestamp": "2026-08-06T12:00:00+00:00"}
    """
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
