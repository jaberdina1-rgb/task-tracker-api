# app/main.py
# Application entry point: creates the FastAPI instance and registers routers.
# Run with: uvicorn app.main:app --reload

from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.api.routes.health import router as health_router
from app.business_rules import validate_status_transition
from app.core.config import settings
from app.core import config  # importing config loads .env via python-dotenv
from app.models import Comment, CommentCreate, TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate
from app import storage

# Create the FastAPI application instance.
app = FastAPI(
    title="Task Tracker API",
    description="Module 1 Task Tracker REST API (FastAPI + local JSON storage).",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8001",
        "http://127.0.0.1:8001",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "null",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers. Task routers will be added in later Module 1 steps.
app.include_router(health_router)


@app.get("/", include_in_schema=False)
def serve_frontend() -> FileResponse:
    frontend_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return FileResponse(frontend_path)


@app.get("/tasks", response_model=list[TaskResponse], tags=["tasks"])
def list_tasks(
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    overdue: Optional[bool] = None,
) -> list[TaskResponse]:
    tasks = storage.get_all_tasks(status=status, priority=priority)
    if overdue is True:
        tasks = [task for task in tasks if task.is_overdue]
    return tasks


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate) -> TaskResponse:
    return storage.add_task(payload)


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def get_task(task_id: str) -> TaskResponse:
    task = storage.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["tasks"])
def update_task_route(task_id: str, payload: TaskUpdate) -> TaskResponse:
    if payload.status is not None:
        existing = storage.get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with id {task_id} not found",
            )
        validate_status_transition(existing.status, payload.status)

    updated = storage.update_task(task_id, payload)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return updated


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task_route(task_id: str) -> Response:
    deleted = storage.delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/tasks/{task_id}/comments", response_model=Comment, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def add_comment(task_id: str, payload: CommentCreate) -> Comment:
    comment = storage.add_comment(task_id, payload)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return comment


@app.get("/tasks/{task_id}/comments", response_model=list[Comment], tags=["tasks"])
def list_comments(task_id: str) -> list[Comment]:
    comments = storage.get_task_comments(task_id)
    if comments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return comments


@app.delete("/tasks/{task_id}/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_comment(task_id: str, comment_id: str) -> Response:
    deleted = storage.delete_task_comment(task_id, comment_id)
    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    if deleted is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comment with id {comment_id} not found for task {task_id}",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.on_event("startup")
async def on_startup() -> None:
    print(f"[startup] APP_ENV={settings.app_env} PORT={settings.port}")

@app.on_event("shutdown")
async def on_shutdown() -> None:
    print("[shutdown] Application is shutting down.")
    