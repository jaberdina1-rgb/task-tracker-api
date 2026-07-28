from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class CommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str

    @field_validator("text", mode="before")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Comment text is required and cannot be blank")
        stripped = value.strip()
        if not stripped:
            raise ValueError("Comment text is required and cannot be blank")
        return stripped


class Comment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    text: str
    created_at: datetime


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: Optional[str] = ""
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: Optional[str] = None
    due_date: Optional[date] = None

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Title is required and cannot be blank")
        stripped = value.strip()
        if not stripped:
            raise ValueError("Title is required and cannot be blank")
        if len(stripped) > 200:
            raise ValueError("Title must be at most 200 characters")
        return stripped


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    description: Optional[str] = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee: Optional[str] = None
    due_date: Optional[date] = None

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("Title is required and cannot be blank")
        stripped = value.strip()
        if not stripped:
            raise ValueError("Title is required and cannot be blank")
        if len(stripped) > 200:
            raise ValueError("Title must be at most 200 characters")
        return stripped


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: Optional[str]
    due_date: Optional[date] = None
    is_overdue: bool = False
    comments: list[Comment] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class HealthResponse(BaseModel):
    """Response schema for GET /health."""

    status: str = Field(..., description="Service status indicator.")
    timestamp: str = Field(..., description="Current server time, ISO 8601 UTC.")
