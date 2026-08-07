from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: Optional[str] = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        """Strip and validate the task title.

        Args:
            v: The raw title value.

        Returns:
            str: The stripped title.

        Raises:
            ValueError: If the stripped title is empty, or exceeds 200
                characters. Pydantic converts this to a 422 response.
        """
        v = v.strip()
        if not v:
            raise ValueError("title cannot be blank")
        if len(v) > 200:
            raise ValueError("title must be at most 200 characters")
        return v


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assignee: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: Optional[str]) -> Optional[str]:
        """Strip and validate an updated task title, if provided.

        [VERIFY] Under Pydantic v2 default field-validator behavior,
        this validator only runs when ``title`` is explicitly present
        in the input payload; the ``None`` default is not passed
        through it unless ``validate_default=True`` is set (it is not,
        here). Confirm this matches the intended distinction between
        "title omitted from the PATCH body" (field untouched) and
        "title explicitly set to null" (would hit the ``v is None``
        branch below).

        Args:
            v: The raw title value, or None if not being changed.

        Returns:
            Optional[str]: None unchanged, or the stripped title.

        Raises:
            ValueError: If the stripped title is empty, or exceeds 200
                characters. Pydantic converts this to a 422 response.
        """
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("title cannot be blank")
        if len(v) > 200:
            raise ValueError("title must be at most 200 characters")
        return v


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: Optional[str]
    created_at: datetime
    updated_at: datetime


class ActivityEntry(BaseModel):
    """One activity log entry. Optional fields are only populated for specific event types:
    - task_title: populated for 'created' and 'deleted' events.
    - changed_fields: populated for 'updated' and 'status_changed' events.
    - from_status / to_status: populated for 'status_changed' events only.
    """

    id: str
    task_id: str
    event_type: str  # "created" | "updated" | "status_changed" | "deleted"
    timestamp: datetime
    task_title: Optional[str] = None
    changed_fields: Optional[list[str]] = None
    from_status: Optional[TaskStatus] = None
    to_status: Optional[TaskStatus] = None
