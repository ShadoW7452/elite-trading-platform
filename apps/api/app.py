from fastapi import FastAPI
from apps.api.bootstrap.router_registry import build_api_router
from apps.api.bootstrap.startup import lifespan
from apps.api.middleware.exception_map import register_exception_handlers
from apps.api.middleware.request_id import RequestIdMiddleware
from platform_core.config import get_settings
from platform_core.observability.logging_config import configure_logging
def create_app() -> FastAPI:
    s = get_settings(); configure_logging(); app = FastAPI(lifespan=lifespan, title=s.app_name, debug=s.debug, docs_url="/docs" if s.docs_enabled else None, redoc_url="/redoc" if s.docs_enabled else None, openapi_url="/openapi.json" if s.docs_enabled else None); app.add_middleware(RequestIdMiddleware); register_exception_handlers(app); app.include_router(build_api_router()); return app
