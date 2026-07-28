# app/api/routes/health.py
# Health-check router. Routes stay thin: HTTP concerns only, no business or
# storage logic.

from datetime import datetime, timezone

from fastapi import APIRouter

from app.models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, status_code=200)
def health_check() -> HealthResponse:
    """Return 200 with service status and the current UTC timestamp."""
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )