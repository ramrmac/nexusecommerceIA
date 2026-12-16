"""Health check endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import get_db
from app.core.config import get_settings
from app.services.ollama import ollama_client

router = APIRouter()
settings = get_settings()


@router.get("/")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@router.get("/db")
async def health_check_db(db: AsyncSession = Depends(get_db)):
    """Database health check."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
        }


@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Readiness check - verifies all dependencies."""
    checks = {}

    # Database
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as e:
        checks["database"] = f"error: {e}"

    # Ollama
    try:
        ollama_ok = await ollama_client.is_available()
        checks["ollama"] = "ok" if ollama_ok else "disconnected"
    except Exception as e:
        checks["ollama"] = f"error: {e}"

    all_healthy = all(v == "ok" for v in checks.values())

    return {
        "ready": all_healthy,
        "checks": checks,
    }


@router.get("/ollama")
async def health_check_ollama():
    """Estado del servicio Ollama (degradado si no responde)."""
    available = await ollama_client.is_available()
    models = []
    if available:
        try:
            models = await ollama_client.available_models()
        except Exception:
            models = []
    return {
        "available": available,
        "default_model": ollama_client.default_model,
        "models": models,
    }


@router.get("/live")
async def liveness_check():
    """Liveness check - minimal check for container orchestration."""
    return {"alive": True}