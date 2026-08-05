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
    return _tasks.get(task_id)


def update_task(task_id: str, payload: TaskUpdate) -> Optional[TaskResponse]:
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
    """All events, newest first."""
    return sorted(_log, key=lambda e: e.timestamp, reverse=True)


def get_activity_by_task(task_id: str) -> list[ActivityEntry]:
    """Events for a single task, newest first."""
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
