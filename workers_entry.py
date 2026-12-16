"""Entrada principal para Cloudflare Python Workers.

VERSIÓN SIN workers.asgi:
El runtime de Cloudflare Python Workers NO expone workers.asgi en este momento.
Este entrypoint usa el modulo workers nativo (fetch, Request, Response) para:
  - Servir archivos estaticos desde el binding ASSETS (frontend React/Vite)
  - Responder a rutas de salud (/health, /health/db)
  - Devolver un error controlado (501) para rutas de API /api/v1/* hasta que
    Cloudflare habilite workers.asgi o se implemente una alternativa.

Cuando workers.asgi este disponible, simplemente descomenta la seccion
"OPCIONAL: usar workers.asgi" y reemplaza el bloque try/except principal.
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
# IMPLEMENTACION ACTUAL: Sin workers.asgi
# -----------------------------------------------------------

from workers import fetch, Request, Response
from workers.kv import KVNamespace
from workers.d1 import D1Database

# Los bindings se inyectan automáticamente por Cloudflare Workers
# Se acceden via variables globales que Workers popula
DB: D1Database = None  # type: ignore
RATE_LIMIT_KV: KVNamespace = None  # type: ignore
ASSETS = None  # type: ignore  # Workers Static Assets binding


async def _serve_asset(request: Request, env) -> Response:
    """Intenta servir un archivo estatico desde el binding ASSETS."""
    try:
        # El binding ASSETS es un objeto que permite obtener archivos
        # por ruta. Intentamos obtener el archivo solicitado.
        asset = await ASSETS.fetch(request.url)
        if asset:
            return asset
    except Exception:
        pass
    return None


async def _health_check(request: Request, env) -> Response:
    """Endpoint de salud basico."""
    return Response(
        '{"status":"healthy","app":"Nexus Affiliate Commerce AI","version":"0.1.0","environment":"production","note":"FastAPI backend requires workers.asgi which is not yet available in Cloudflare Python Workers runtime"}',
        status=200,
        headers={"Content-Type": "application/json"},
    )


async def _health_db(request: Request, env) -> Response:
    """Endpoint de salud de base de datos (D1)."""
    try:
        if DB is not None:
            result = await DB.prepare("SELECT 1").bind().run()
            if result:
                return Response(
                    '{"status":"healthy","database":"connected"}',
                    status=200,
                    headers={"Content-Type": "application/json"},
                )
        return Response(
            '{"status":"unhealthy","database":"not configured"}',
            status=503,
            headers={"Content-Type": "application/json"},
        )
    except Exception as e:
        return Response(
            f'{{"status":"unhealthy","database":"disconnected","error":"{str(e)}"}}',
            status=503,
            headers={"Content-Type": "application/json"},
        )


async def _api_not_implemented(request: Request, env) -> Response:
    """Respuesta para rutas de API que requieren FastAPI (no disponible sin workers.asgi)."""
    return Response(
        '{"error":"Not Implemented","message":"FastAPI backend requires workers.asgi which is not available in Cloudflare Python Workers runtime. Frontend static assets are served.","workaround":"Use Cloudflare Functions for backend API or wait for workers.asgi support"}',
        status=501,
        headers={"Content-Type": "application/json"},
    )


async def _serve_frontend(request: Request, env) -> Response:
    """Sirve el frontend estatico desde Workers Static Assets."""
    asset = await _serve_asset(request, env)
    if asset:
        return asset
    # Fallback: servir index.html para rutas SPA
    try:
        return await ASSETS.fetch("https://nexusecommerceia.ramrmac.workers.dev/index.html")
    except Exception:
        return Response(
            "Frontend not available",
            status=404,
            headers={"Content-Type": "text/plain"},
        )


async def on_fetch(request: Request, env) -> Response:
    """Punto de entrada principal del Worker."""
    url = request.url
    path = request.url.split("/")[-1] if "/" in request.url else request.url

    # Rutas de API -> 501 (requieren FastAPI + workers.asgi)
    if "/api/v1/" in url or url.endswith("/api/v1"):
        return await _api_not_implemented(request, env)

    # Health checks
    if url.endswith("/health"):
        return await _health_check(request, env)
    if url.endswith("/health/db"):
        return await _health_db(request, env)

    # Frontend estatico (SPA)
    return await _serve_frontend(request, env)


# El objeto Default es lo que Cloudflare espera como entrypoint
Default = on_fetch