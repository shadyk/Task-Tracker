from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.models import (
    ActivityEntry,
    TaskCreate,
    TaskPriority,
    TaskResponse,
    TaskStatus,
    TaskUpdate,
)

_tasks: dict[str, TaskResponse] = {}
_log: list[ActivityEntry] = []


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _log_event(
    task_id: str,
    event_type: str,
    task_title: str | None = None,
    changed_fields: list[str] | None = None,
    from_status: TaskStatus | None = None,
    to_status: TaskStatus | None = None,
) -> None:
    entry = ActivityEntry(
        id=str(uuid4()),
        task_id=task_id,
        event_type=event_type,
        timestamp=datetime.now(timezone.utc),
        task_title=task_title,
        changed_fields=changed_fields,
        from_status=from_status,
        to_status=to_status,
    )
    _log.append(entry)


# ---------------------------------------------------------------------------
# Task CRUD
# ---------------------------------------------------------------------------

def add_task(payload: TaskCreate) -> TaskResponse:
    """Create and store a new task, logging a "created" activity event.

    Args:
        payload: Validated task-creation data.

    Returns:
        TaskResponse: The stored task, with a generated ``id`` and
        ``created_at``/``updated_at`` set to the current UTC time.

    Raises:
        None.
    """
    now = datetime.now(timezone.utc)
    task = TaskResponse(
        id=str(uuid4()),
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        assignee=payload.assignee,
        created_at=now,
        updated_at=now,
    )
    _tasks[task.id] = task
    _log_event(task_id=task.id, event_type="created", task_title=task.title)
    return task


def get_all_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    assignee: Optional[str] = None,
    q: Optional[str] = None,
) -> list[TaskResponse]:
    """Return stored tasks, optionally filtered.

    Filters combine with AND logic. ``status`` and ``priority`` are
    exact enum matches; ``assignee`` is a case-insensitive exact match
    (tasks with ``assignee=None`` never match); ``q`` is a
    case-insensitive substring match against title or description.

    Args:
        status: Exact-match filter on task status.
        priority: Exact-match filter on task priority.
        assignee: Case-insensitive exact match on assignee.
        q: Case-insensitive substring match on title or description.

    Returns:
        list[TaskResponse]: Tasks matching all supplied filters, in
        dict-iteration (insertion) order.

    Raises:
        None.
    """
    tasks = list(_tasks.values())
    if status is not None:
        tasks = [t for t in tasks if t.status == status]
    if priority is not None:
        tasks = [t for t in tasks if t.priority == priority]
    if assignee is not None:
        needle = assignee.lower()
        tasks = [t for t in tasks if t.assignee is not None and t.assignee.lower() == needle]
    if q is not None:
        needle = q.lower()
        tasks = [t for t in tasks if needle in t.title.lower() or needle in (t.description or "").lower()]
    return tasks


def get_task_by_id(task_id: str) -> Optional[TaskResponse]:
    """Look up a task by id.

    Args:
        task_id: The task's UUID string.

    Returns:
        Optional[TaskResponse]: The task, or None if no task with
        ``task_id`` exists.

    Raises:
        None.
    """
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
    """Apply a partial update to a task and log the corresponding activity event.

    Only fields explicitly set on ``payload`` are applied. If no fields
    are set, the task is returned unchanged and no event is logged. If
    ``status`` is among the changed fields and its value actually
    differs from the task's current status, a single "status_changed"
    event is logged (listing all changed field names) instead of an
    "updated" event, even when other fields changed in the same
    request. If ``status`` is sent but equals the current value, and no
    other fields changed, no event is logged.

    Note: This function does not itself validate status transitions;
    that check happens in ``app.main.update_task`` before this function
    is called.

    Args:
        task_id: The task's UUID string.
        payload: Fields to update; unset fields are left unchanged.

    Returns:
        Optional[TaskResponse]: The updated task, or None if no task
        with ``task_id`` exists.

    Raises:
        None.
    """
    task = _tasks.get(task_id)
    if task is None:
        return None

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return task

    original_status = task.status
    updated = task.model_copy(
        update={**updates, "updated_at": datetime.now(timezone.utc)}
    )
    _tasks[task_id] = updated

    status_actually_changed = "status" in updates and original_status != updated.status
    non_status_fields = [k for k in updates if k != "status"]

    if status_actually_changed:
        _log_event(
            task_id=task_id,
            event_type="status_changed",
            changed_fields=list(updates.keys()),
            from_status=original_status,
            to_status=updated.status,
        )
    elif non_status_fields:
        _log_event(
            task_id=task_id,
            event_type="updated",
            changed_fields=non_status_fields,
        )
    # status sent but value unchanged and no other fields → no log entry

    return updated


def delete_task(task_id: str) -> bool:
    """Remove a task from storage and log a "deleted" activity event.

    The task's prior activity events remain in the global log after
    deletion.

    Args:
        task_id: The task's UUID string.

    Returns:
        bool: True if a task was found and deleted, False if no task
        with ``task_id`` existed.

    Raises:
        None.
    """
    task = _tasks.get(task_id)
    if task is None:
        return False
    title = task.title
    del _tasks[task_id]
    _log_event(task_id=task_id, event_type="deleted", task_title=title)
    return True


# ---------------------------------------------------------------------------
# Activity log
# ---------------------------------------------------------------------------

def get_activity_log() -> list[ActivityEntry]:
    """Return every activity log event across all tasks, newest first.

    Returns:
        list[ActivityEntry]: All events, sorted by timestamp descending.

    Raises:
        None.
    """
    return sorted(_log, key=lambda e: e.timestamp, reverse=True)


def get_activity_by_task(task_id: str) -> list[ActivityEntry]:
    """Return activity log events for one task, newest first.

    Does not check whether the task currently exists; events for
    deleted tasks are still returned here (the 404-for-deleted-task
    behavior is enforced by the caller, ``app.main.get_task_activity``).

    Args:
        task_id: The task's UUID string.

    Returns:
        list[ActivityEntry]: Matching events, sorted by timestamp
        descending. Empty list if none match.

    Raises:
        None.
    """
    return sorted(
        [e for e in _log if e.task_id == task_id],
        key=lambda e: e.timestamp,
        reverse=True,
    )


# ---------------------------------------------------------------------------
# Test helper
# ---------------------------------------------------------------------------

def _reset() -> None:
    _tasks.clear()
    _log.clear()
