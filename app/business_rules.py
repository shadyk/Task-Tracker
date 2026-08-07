from fastapi import HTTPException, status
from app.models import TaskStatus

VALID_TRANSITIONS: frozenset[tuple[TaskStatus, TaskStatus]] = frozenset({
    (TaskStatus.TODO, TaskStatus.IN_PROGRESS),
    (TaskStatus.IN_PROGRESS, TaskStatus.DONE),
    (TaskStatus.DONE, TaskStatus.IN_PROGRESS),
})


def validate_status_transition(current: TaskStatus, new: TaskStatus) -> None:
    """Validate a task status transition, raising if it is not allowed.

    A same-status transition (``current == new``) is always allowed as
    a no-op. Otherwise the ``(current, new)`` pair must appear in
    ``VALID_TRANSITIONS``: ToDo->InProgress, InProgress->Done, and
    Done->InProgress.

    Args:
        current: The task's current status.
        new: The requested new status.

    Returns:
        None.

    Raises:
        HTTPException: 422 Unprocessable Entity if ``(current, new)``
            is not in ``VALID_TRANSITIONS`` and ``current != new``. The
            error detail lists all allowed transitions.
    """
    if current == new:
        return

    if (current, new) not in VALID_TRANSITIONS:
        allowed = sorted({f"{f.value}->{t.value}" for f, t in VALID_TRANSITIONS})
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status transition from {current.value} to {new.value}. Allowed transitions: {allowed}",
        )
