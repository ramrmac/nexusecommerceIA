"""Entrada principal para Cloudflare Python Workers."""

from workers import asgi
from backend.app.main import create_app

# Los bindings se inyectan automáticamente por Cloudflare Workers
# Se acceden via variables globales que Workers popula
DB = None  # type: ignore
RATE_LIMIT_KV = None  # type: ignore
AI = None  # type: ignore

# Crear app FastAPI con bindings inyectados
app = create_app(
    d1_database=DB,
    rate_limit_kv=RATE_LIMIT_KV,
    ai_binding=AI,
)

# Adaptador ASGI oficial de Cloudflare
Default = asgi.entrypoint(app)