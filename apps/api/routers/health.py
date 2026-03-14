from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from apps.api.dependencies.db import db_session_dependency
from apps.api.schemas.health import HealthResponse
from platform_core.config import get_settings
router = APIRouter(prefix="/health", tags=["health"])
@router.get("/live", response_model=HealthResponse)
def live() -> HealthResponse:
    s = get_settings(); return HealthResponse(status="ok", service=s.app_name, environment=s.app_env.value)
@router.get("/ready", response_model=HealthResponse)
def ready(db: Session = Depends(db_session_dependency)) -> HealthResponse:
    s = get_settings(); db.execute(text("SELECT 1")); return HealthResponse(status="ready", service=s.app_name, environment=s.app_env.value)
