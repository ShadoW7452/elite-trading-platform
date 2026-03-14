from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import inspect
from platform_core.config import get_settings
from platform_core.infrastructure.db import Base, SessionLocal, engine
from platform_core.infrastructure.db import models as _models  # noqa: F401
from platform_core.services.audit_service import AuditService
from platform_core.services.outbox_service import OutboxService
from platform_core.services.platform_state_service import PlatformStateService
from platform_core.shared import Environment
@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    if settings.app_env in {Environment.DEVELOPMENT, Environment.TEST}:
        Base.metadata.create_all(bind=engine)
    else:
        existing_tables = set(Base.metadata.tables)
        with engine.begin() as conn:
            inspector = inspect(conn); available_tables = set(inspector.get_table_names())
        missing_tables = existing_tables - available_tables
        if missing_tables:
            raise RuntimeError(f'Database schema bootstrap is disabled outside development/test; missing tables: {sorted(missing_tables)}')
    with SessionLocal() as db:
        PlatformStateService(AuditService(), OutboxService()).bootstrap_if_missing(db); db.commit()
    yield
