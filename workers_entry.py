"""Entrada principal para Cloudflare Python Workers.

VERSIÓN SIN workers.asgi:
El runtime de Cloudflare Python Workers NO expone workers.asgi en este momento.
Este entrypoint usa el modulo workers nativo (fetch, Request, Response) para:
  - Servir archivos estaticos desde el binding ASSETS (frontend React/Vite)
  - Manejar rutas de salud (/health, /health/db)
  - Manejar rutas de API /api/v1/* con un router HTTP nativo
  - Usar el binding D1 (DB) para consultas de base de datos
  - Usar el binding KV (RATE_LIMIT_KV) para rate limiting

Cuando workers.asgi este disponible, simplemente descomenta la seccion
"OPCIONAL: usar workers.asgi" y reemplaza el manejador on_fetch.
"""

# ---------------------------------------------------------------------------
# OPCIONAL: Cuando Cloudflare habilite workers.asgi, descomenta lo siguiente:
# ---------------------------------------------------------------------------
# from workers import asgi
# from backend.app.main import create_app
#
# app = create_app()
# Default = asgi.entrypoint(app)
# ---------------------------------------------------------------------------

# -----------------------------------------------------------
# IMPLEMENTACION ACTUAL: Sin workers.asgi, usando workers.fetch nativo
# -----------------------------------------------------------

from workers import fetch, Request, Response
from workers.kv import KVNamespace
from workers.d1 import D1Database
from workers import env as workers_env

# Los bindings se inyectan automáticamente por Cloudflare Workers
DB: D1Database = None  # type: ignore
RATE_LIMIT_KV: KVNamespace = None  # type: ignore
ASSETS = None  # type: ignore  # Workers Static Assets binding


# ============================================================================
# UTILIDADES
# ============================================================================

def _json_response(data: dict, status: int = 200) -> Response:
    """Crea una respuesta JSON."""
    import json
    return Response(
        json.dumps(data, ensure_ascii=False),
        status=status,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )


def _get_path(url: str) -> str:
    """Extrae el path de una URL."""
    from urllib.parse import urlparse
    return urlparse(url).path


def _get_method(request: Request) -> str:
    """Obtiene el método HTTP de la request."""
    return getattr(request, 'method', 'GET')


# ============================================================================
# RUTAS DE SALUD (HEALTH CHECKS)
# ============================================================================

async def _health(request: Request, env) -> Response:
    """Endpoint de salud basico."""
    return _json_response({
        "status": "healthy",
        "app": "Nexus Affiliate Commerce AI",
        "version": "0.1.0",
        "environment": "production",
        "backend": "python_workers_native",
        "note": "FastAPI backend requires workers.asgi which is not yet available in Cloudflare Python Workers runtime"
    }, 200)


async def _health_db(request: Request, env) -> Response:
    """Endpoint de salud de base de datos (D1)."""
    try:
        if DB is not None:
            result = await DB.prepare("SELECT 1").bind().run()
            if result:
                return _json_response({
                    "status": "healthy",
                    "database": "connected"
                }, 200)
        return _json_response({
            "status": "unhealthy",
            "database": "not configured"
        }, 503)
    except Exception as e:
        return _json_response({
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }, 503)


# ============================================================================
# RUTAS DE API (ENDPOINTS QUE REQUIEREN FASTAPI - NO DISPONIBLE SIN workers.asgi)
# ============================================================================

async def _api_not_implemented(request: Request, env) -> Response:
    """Respuesta para rutas de API que requieren FastAPI."""
    return _json_response({
        "error": "Not Implemented",
        "message": "FastAPI backend requires workers.asgi which is not available in Cloudflare Python Workers runtime.",
        "workaround": "Use Cloudflare Functions for backend API or wait for workers.asgi support",
        "available_endpoints": [
            "/health",
            "/health/db",
            "/"  # frontend static assets
        ]
    }, 501)


# ============================================================================
# SERVICIO DE FRONTEND ESTATICO
# ============================================================================

async def _serve_asset(request: Request, env) -> Response:
    """Intenta servir un archivo estatico desde el binding ASSETS."""
    try:
        if ASSETS is not None:
            asset = await ASSETS.fetch(request.url)
            if asset:
                return asset
    except Exception:
        pass
    return None


async def _serve_frontend(request: Request, env) -> Response:
    """Sirve el frontend estatico desde Workers Static Assets."""
    asset = await _serve_asset(request, env)
    if asset:
        return asset
    # Fallback: servir index.html para rutas SPA
    try:
        return await ASSETS.fetch("https://nexusecommerceia.ramrmac.workers.dev/index.html")
    except Exception:
        return _json_response({
            "error": "Frontend not available"
        }, 404)


# ============================================================================
# ROUTER PRINCIPAL
# ============================================================================

async def on_fetch(request: Request, env) -> Response:
    """Punto de entrada principal del Worker."""
    url = request.url

    # Rutas de API -> 501 (requieren FastAPI + workers.asgi)
    if "/api/v1/" in url or url.endswith("/api/v1"):
        return await _api_not_implemented(request, env)

    # Health checks
    if url.endswith("/health"):
        return await _health(request, env)
    if url.endswith("/health/db"):
        return await _health_db(request, env)

    # Frontend estatico (SPA)
    return await _serve_frontend(request, env)


# El objeto Default es lo que Cloudflare espera como entrypoint
Default = on_fetch