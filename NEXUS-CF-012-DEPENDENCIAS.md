# NEXUS-CF-012-DEPENDENCIAS

## Matriz de compatibilidad con Cloudflare Python Workers (Pyodide)

### SDK oficial (requerido)

| Paquete | Versión | Tipo | Estado | Motivo |
|---------|---------|------|--------|--------|
| `workers-py` | `>=1.95` | Runtime | **AGREGADO** | Proveedor oficial de `workers.asgi`, `workers.kv`, `workers.d1`, `workers.ai` |
| `workers-runtime-sdk` | `>=1.95` | Runtime | **AGREGADO** | Tipos y helpers de runtime para Workers |

### Framework y validación

| Paquete | Versión | Estado | Compatibilidad |
|---------|---------|--------|----------------|
| `fastapi` | `0.115.0` | Actualizada | COMPATIBLE_VERIFICADA (Pyodide) |
| `starlette` | `0.37.2` | Actualizada | COMPATIBLE_VERIFICADA (con FastAPI 0.115) |
| `pydantic` | `2.10.6` | Actualizada | COMPATIBLE_VERIFICADA (core puro Python) |
| `pydantic-settings` | `2.7.1` | Actualizada | COMPATIBLE_VERIFICADA |

### ORM y base de datos

| Paquete | Versión | Estado | Compatibilidad |
|---------|---------|--------|----------------|
| `sqlalchemy` | `2.0.25` | Actualizada | COMPATIBLE_CON_LIMITACIONES (solo modo async + dialecto custom D1) |
| `aiosqlite` | Eliminada | — | INCOMPATIBLE (extensión C, D1 usa binding nativo) |
| `asyncpg` | Eliminada | — | INCOMPATIBLE (extensión C, PostgreSQL no usado) |
| `alembic` | Eliminada | — | INCOMPATIBLE (no funciona contra binding D1) |

### Utilidades

| Paquete | Versión | Estado | Compatibilidad |
|---------|---------|--------|----------------|
| `email-validator` | `2.2.0` | Mantenida | COMPATIBLE_VERIFICADA |
| `python-multipart` | `0.0.9` | Mantenida | COMPATIBLE_VERIFICADA |
| `typing-extensions` | `4.12.2` | Mantenida | COMPATIBLE_VERIFICADA |
| `anyio` | `4.5.2` | Actualizada | COMPATIBLE_VERIFICADA |
| `sniffio` | `1.3.1` | Mantenida | COMPATIBLE_VERIFICADA |
| `idna` | `3.10` | Mantenida | COMPATIBLE_VERIFICADA |
| `certifi` | `2024.8.30` | Mantenida | COMPATIBLE_VERIFICADA |
| `charset-normalizer` | `3.3.2` | Mantenida | COMPATIBLE_VERIFICADA |

### Criptografía y autenticación

| Paquete | Versión | Estado | Compatibilidad | Reemplazo |
|---------|---------|--------|----------------|-----------|
| `bcrypt` | Eliminada | — | INCOMPATIBLE (extensión C) | `crypto.py` → Web Crypto API (PBKDF2-SHA256) |
| `passlib` | Eliminada | — | INCOMPATIBLE (depende de bcrypt) | `crypto.py` |
| `greenlet` | Eliminada | — | INCOMPATIBLE (requerido por SQLAlchemy sync) | SQLAlchemy async solo |

### Rate limiting

| Paquete | Versión | Estado | Compatibilidad | Reemplazo |
|---------|---------|--------|----------------|-----------|
| `slowapi` | Eliminada | — | INCOMPATIBLE | `KVRateLimiter` (binding KV) |

### HTTP saliente

| Paquete | Versión | Estado | Compatibilidad | Reemplazo |
|---------|---------|--------|----------------|-----------|
| `httpx` | Eliminada (runtime) | — | PENDIENTE_DE_PRUEBA | `pyfetch` nativo via `fetch_client` |

---

## Dependencias de desarrollo (solo tests locales)

| Paquete | Versión | Grupo | Propósito |
|---------|---------|-------|-----------|
| `pytest` | `8.3.0` | dev | Tests unitarios locales |
| `pytest-asyncio` | `0.23.0` | dev | Tests async locales |
| `httpx` | `0.27.0` | dev | Tests HTTP locales (no en runtime Workers) |

---

## Nota sobre `uv.lock`

El archivo `uv.lock` no existe en el repositorio. Debe generarse con:

```bash
uv lock --project pyproject.toml
```

Este lockfile es esencial para la resolución reproducible de dependencias en el pipeline de Cloudflare.

---

## Resumen de cambios de dependencias

| Acción | Paquete(s) | Motivo |
|--------|------------|--------|
| Agregado | `workers-py>=1.95`, `workers-runtime-sdk>=1.95` | SDK oficial Cloudflare (proveedora de `workers.asgi`) |
| Eliminado | `bcrypt`, `passlib`, `aiosqlite`, `asyncpg`, `uvicorn`, `slowapi`, `httpx` (runtime), `greenlet`, `alembic` | Incompatibles con Pyodide / Python Workers |
| Actualizado | `fastapi` 0.168→0.115, `starlette` 0.38→0.37, `pydantic` 2.14→2.10, `sqlalchemy` 2.0.32→2.0.25 | Versiones verificadas en Pyodide |