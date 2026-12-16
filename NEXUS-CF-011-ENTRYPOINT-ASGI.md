# NEXUS-CF-011-ENTRYPOINT-ASGI

## 1. Patrón oficial Cloudflare Python Workers

Según la documentación oficial de Cloudflare (Python Workers + FastAPI), el entrypoint debe ser:

```python
# workers_entry.py
from workers import asgi
from app.main import app  # o create_app()

Default = asgi.entrypoint(app)
```

## 2. Estado actual del entrypoint

### `workers_entry.py` (actual)

```python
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
```

**Análisis:**
- ✅ Importa `from workers import asgi` (patrón correcto)
- ✅ Usa `asgi.entrypoint(app)` (patrón correcto)
- ✅ Expone `Default` (requerido por Wrangler)
- ✅ Inyecta bindings D1, KV, AI via globals
- ✅ Usa `create_app()` factory (correcto para testing)

### `backend/app/main.py` - Factory `create_app()`

```python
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
        lifespan=lifespan,
    )
    # ... middleware, routers, health checks
    return app
```

**Análisis:**
- ✅ Factory pattern permite testing sin bindings reales
- ✅ Lifespan inicializa crypto, DB D1, rate limiter, AI
- ✅ Health checks en `/health` y `/health/db`
- ✅ Router API v1 en `/api/v1`

## 3. Verificación de imports necesarios

El entrypoint debe poder importar sin errores:

| Import | Origen | Estado |
|--------|--------|--------|
| `from workers import asgi` | `workers-py` SDK | ✅ Requiere `workers-py>=1.90` |
| `from backend.app.main import create_app` | Código local | ✅ |
| `from app.core.config import get_settings` | Código local | ✅ |
| `from app.core.database_d1 import init_db_d1` | Código local | ✅ |
| `from app.core.crypto import init_crypto` | Código local | ✅ |
| `from app.core.rate_limit_kv import KVRateLimiter` | Código local | ✅ |
| `from app.api.v1.router import api_router` | Código local | ✅ |

## 4. Compatibilidad con `workers.asgi`

### Versión mínima requerida

- `workers-py >= 1.90` (diciembre 2024) — Primera versión con `workers.asgi` estable
- `workers-py >= 1.95` (recomendado 2025) — Correcciones Pyodide, mejor compatibilidad

### Qué proporciona `workers.asgi`

```python
# En workers-py >= 1.90:
from workers import asgi

# asgi.entrypoint(app) -> Retorna handler compatible con Workers fetch API
# Maneja: request/response, streaming, websockets, lifecycle
```

### Qué NO hacer

- ❌ `pip install asgi` — No existe paquete separado
- ❌ `from asgi import ...` — Módulo incorrecto
- ❌ `from workers.asgi import entrypoint` — Importar submódulo directamente (puede fallar)
- ✅ `from workers import asgi` — Import oficial documentado

## 5. Bindings inyectados por Workers

En `workers_entry.py`, las variables globales se inyectan automáticamente:

```python
# Estas variables son pobladas por el runtime de Cloudflare Workers
# ANTES de ejecutar el módulo
DB = None  # type: ignore          # -> D1Database binding
RATE_LIMIT_KV = None  # type: ignore  # -> KVNamespace binding
AI = None  # type: ignore          # -> AI binding
```

En `wrangler.toml`:
```toml
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "6d1bbcdd-ec6a-439b-863a-dec229180aac"

[[kv_namespaces]]
binding = "RATE_LIMIT_KV"
id = "10e2c13940624328ac83b586b2fec6cc"

[ai]
binding = "AI"
```

## 6. Pruebas de validación del entrypoint

### Prueba A: Importación del SDK

```bash
# En entorno con workers-py instalado
python -c "from workers import asgi; print('OK:', asgi.__file__)"
```

### Prueba B: Importación completa entrypoint

```bash
python -c "
import sys
sys.path.insert(0, 'backend')
from workers_entry import Default
print('Default type:', type(Default))
print('Default:', Default)
"
```

### Prueba C: Creación de app FastAPI

```bash
python -c "
import sys
sys.path.insert(0, 'backend')
from backend.app.main import create_app
app = create_app()
print('App:', app)
print('Routes:', [r.path for r in app.routes])
"
```

### Prueba D: Lifespan initialization (mock)

```python
# test_lifespan.py
import asyncio
from unittest.mock import MagicMock

async def test():
    # Mock D1 binding
    mock_db = MagicMock()
    mock_db.prepare = MagicMock(return_value=MagicMock(
        bind=MagicMock(return_value=MagicMock(run=asyncio.coroutine(lambda: None)))
    ))
    
    # Mock KV binding
    mock_kv = MagicMock()
    mock_kv.get = asyncio.coroutine(lambda *a, **k: None)
    mock_kv.put = asyncio.coroutine(lambda *a, **k: None)
    
    from backend.app.main import create_app
    app = create_app(d1_database=mock_db, rate_limit_kv=mock_kv, ai_binding=None)
    print('App created:', app.title)
    print('Lifespan:', app.router.lifespan_context)

asyncio.run(test())
```

## 5. Configuración Wrangler para entrypoint

```toml
# wrangler.toml
name = "nexusecommerceia"
main = "workers_entry.py"  # Apunta al entrypoint ASGI
compatibility_date = "2024-12-01"
compatibility_flags = ["python_workers", "global_navigator"]

[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"
run_worker_first = true
```

**Puntos clave:**
- `main = "workers_entry.py"` — Debe apuntar al archivo con `Default = asgi.entrypoint(app)`
- `run_worker_first = true` dentro de `[assets]` — Worker intercepta `/api/*` antes que assets SPA
- `compatibility_flags = ["python_workers"]` — Habilita runtime Python

## 6. Checklist de validación ASGI

| Verificación | Comando | Esperado |
|--------------|---------|----------|
| SDK instalado | `python -c "import workers; print(workers.__version__)"` | `>=1.90` |
| asgi disponible | `python -c "from workers import asgi; print('OK')"` | Sin error |
| Entrypoint importa | `python -c "from workers_entry import Default"` | Sin error |
| App se crea | `python -c "from backend.app.main import create_app; create_app()"` | FastAPI instance |
| Rutas API | `python -c "from backend.app.main import create_app; app=create_app(); print([r.path for r in app.routes if r.path.startswith('/api')])"` | `/api/v1/...` |
| Health check | `python -c "from backend.app.main import create_app; app=create_app(); print('/health' in [r.path for r in app.routes])"` | `True` |

---

**Resultado:** El entrypoint ASGI está **correctamente implementado** siguiendo el patrón oficial. El único bloqueante es la ausencia de `workers-py` en las dependencias.