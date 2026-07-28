import json
import uuid
from datetime import date, datetime, timezone
from pathlib import Path

from app.models import Comment, CommentCreate, TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate

# Persisted alongside this module, per ADR-001. Tests can redirect this path
# by monkeypatching DATA_FILE before calling any storage function.
DATA_FILE = Path(__file__).resolve().parent / "tasks.json"


def _is_task_overdue(task: TaskResponse) -> bool:
    if task.due_date is None or task.status == TaskStatus.DONE:
        return False
    return task.due_date < datetime.now().date()


def _load_tasks() -> dict[str, TaskResponse]:
    """Read all tasks from disk. Creates an empty file if missing, treats an
    empty file as an empty list, and raises a clear error on invalid JSON."""
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text("[]", encoding="utf-8")
        return {}

    raw = DATA_FILE.read_text(encoding="utf-8").strip()
    if not raw:
        return {}

    try:
        records = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"tasks.json contains invalid JSON: {exc}") from exc

    tasks: dict[str, TaskResponse] = {}
    for record in records:
        task = TaskResponse(**record)
        tasks[task.id] = task.model_copy(update={"is_overdue": _is_task_overdue(task)})
    return tasks


def _save_tasks(tasks: dict[str, TaskResponse]) -> None:
    """Write all tasks back to disk as a JSON array."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = [task.model_dump(mode="json", exclude={"is_overdue"}) for task in tasks.values()]
    DATA_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def add_task(payload: TaskCreate) -> TaskResponse:
    tasks = _load_tasks()
    now = datetime.now(timezone.utc)
    task = TaskResponse(
        id=str(uuid.uuid4()),
        title=payload.title,
        description=payload.description or "",
        status=payload.status,
        priority=payload.priority,
        assignee=payload.assignee,
        due_date=payload.due_date,
        created_at=now,
        updated_at=now,
    )
    task = task.model_copy(update={"is_overdue": _is_task_overdue(task)})
    tasks[task.id] = task
    _save_tasks(tasks)
    return task


def get_all_tasks(
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
) -> list[TaskResponse]:
    tasks = list(_load_tasks().values())
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    if priority is not None:
        tasks = [task for task in tasks if task.priority == priority]
    return tasks


def get_task_by_id(task_id: str) -> TaskResponse | None:
    return _load_tasks().get(task_id)


def add_comment(task_id: str, payload: CommentCreate) -> Comment | None:
    tasks = _load_tasks()
    task = tasks.get(task_id)
    if task is None:
        return None

    now = datetime.now(timezone.utc)
    comment = Comment(
        id=str(uuid.uuid4()),
        text=payload.text,
        created_at=now,
    )
    updated_task = task.model_copy(update={"comments": [*task.comments, comment]})
    tasks[task_id] = updated_task
    _save_tasks(tasks)
    return comment


def get_task_comments(task_id: str) -> list[Comment] | None:
    task = _load_tasks().get(task_id)
    if task is None:
        return None
    return task.comments


def delete_task_comment(task_id: str, comment_id: str) -> bool | None:
    tasks = _load_tasks()
    task = tasks.get(task_id)
    if task is None:
        return None

    remaining_comments = [comment for comment in task.comments if comment.id != comment_id]
    if len(remaining_comments) == len(task.comments):
        return False

    tasks[task_id] = task.model_copy(update={"comments": remaining_comments})
    _save_tasks(tasks)
    return True


def update_task(task_id: str, payload: TaskUpdate) -> TaskResponse | None:
    tasks = _load_tasks()
    existing = tasks.get(task_id)
    if existing is None:
        return None  # Not found: file is left untouched, nothing overwritten.

    updates = payload.model_dump(exclude_unset=True)
    updated = existing.model_copy(
        update={**updates, "updated_at": datetime.now(timezone.utc)}
    )
    updated = updated.model_copy(update={"is_overdue": _is_task_overdue(updated)})
    tasks[task_id] = updated
    _save_tasks(tasks)
    return updated


def delete_task(task_id: str) -> bool:
    tasks = _load_tasks()
    if task_id not in tasks:
        return False
    del tasks[task_id]
    _save_tasks(tasks)
    return True


def _reset() -> None:
    """Test helper: wipe all tasks (used by pytest fixtures)."""
    _save_tasks({})