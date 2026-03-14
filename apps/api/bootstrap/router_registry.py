from fastapi import APIRouter
from apps.api.routers import auth, health
from platform_core.config import get_settings
def build_api_router() -> APIRouter:
    settings = get_settings(); router = APIRouter(prefix=settings.api_v1_prefix); router.include_router(health.router); router.include_router(auth.router); return router
