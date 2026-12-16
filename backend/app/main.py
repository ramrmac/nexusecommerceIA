"""Nexus Affiliate Commerce AI - FastAPI Application."""

import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from app.core.config import get_settings
from app.core.database_d1 import init_db_d1, close_db_d1, get_db_d1
from app.core.crypto import init_crypto, jwt_handler, hash_handler
from app.core.rate_limit_kv import KVRateLimiter
from app.api.v1.router import api_router

settings = get_settings()

# Variables globales para bindings (se inyectan en lifespan)
_d1_database = None
_rate_limit_kv = None
_ai_binding = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _d1_database, _rate_limit_kv, _ai_binding
    
    # Inicializar crypto
    init_crypto(settings.SECRET_KEY)
    
    # Inicializar DB D1
    await init_db_d1(_d1_database)
    
    # Rate limiter
    app.state.rate_limiter = KVRateLimiter(_rate_limit_kv)
    
    # AI binding
    app.state.ai = _ai_binding
    
    yield
    
    await close_db_d1()

def create_app(
    d1_database: Optional[Any] = None,
    rate_limit_kv: Optional[Any] = None,
    ai_binding: Optional[Any] = None
) -> FastAPI:
    global _d1_database, _rate_limit_kv, _ai_binding
    
    # Guardar bindings para lifespan
    _d1_database = d1_database
    _rate_limit_kv = rate_limit_kv
    _ai_binding = ai_binding
    
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Backend API for Nexus Affiliate Commerce AI",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Middleware request ID
    @app.middleware("http")
    async def correlation_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    
    # Health checks
    @app.get("/health", tags=["Health"])
    async def health_check() -> Dict[str, Any]:
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }
    
    @app.get("/health/db", tags=["Health"])
    async def health_check_db() -> Dict[str, Any]:
        try:
            if _d1_database:
                await _d1_database.prepare("SELECT 1").bind().run()
                return {"status": "healthy", "database": "connected"}
            return {"status": "unhealthy", "database": "not configured"}
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"status": "unhealthy", "database": "disconnected", "error": str(e)},
            )
    
    # Include API router
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    
    return app

# Para Workers
def get_app(
    d1_database: Optional[Any] = None,
    rate_limit_kv: Optional[Any] = None,
    ai_binding: Optional[Any] = None
) -> FastAPI:
    return create_app(d1_database, rate_limit_kv, ai_binding)

app = create_app()