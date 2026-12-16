# NEXUS-CF-011-DEPENDENCIAS

## 1. Análisis de compatibilidad Pyodide / Python Workers

### Paquetes que NO funcionan en Pyodide (Cloudflare Python Workers)

| Paquete | Motivo | Alternativa |
|---------|--------|-------------|
| `bcrypt` | Extensión C nativa | `passlib` con `bcrypt` deshabilitado o `argon2-cffi` (si compila) |
| `python-jose` | Dependencias criptográficas nativas | `workers` SDK usa Web Crypto API nativo |
| `passlib` | Requiere `bcrypt` nativo | Implementación propia con Web Crypto (ya existe en `crypto.py`) |
| `uvicorn` | Servidor ASGI nativo | No necesario: Workers provee runtime ASGI |
| `aiosqlite` | Extensión C (SQLite) | D1 binding nativo vía `workers.d1` |
| `asyncpg` | Extensión C (PostgreSQL) | No aplicable (usar D1) |
| `httpx` | Funciona pero con limitaciones | `pyfetch` nativo / `workers.fetch` |
| `greenlet` | Requerido por SQLAlchemy sync | Usar SQLAlchemy asyncのみ |

### Paquetes COMPATIBLES verificados (Pyodide / Python 3.11+)

| Paquete | Versión mínima | Notas |
|---------|----------------|-------|
| `fastapi` | 0.115.0 | ✅ Funciona |
| `starlette` | 0.37.2 | ✅ Funciona |
| `pydantic` | 2.10.6 | ✅ Funciona (core puro Python) |
| `pydantic-settings` | 2.7.1 | ✅ Funciona |
| `sqlalchemy` | 2.0.25 | ⚠️ Solo modo async + dialecto custom para D1 |
| `email-validator` | 2.2.0 | ✅ Funciona |
| `python-multipart` | 0.0.9 | ✅ Funciona |
| `typing-extensions` | 4.12.2 | ✅ Stdlib backport |
| `anyio` | 4.5.2 | ✅ Requerido por FastAPI |
| `sniffio` | 1.3.1 | ✅ |
| `idna` | 3.10 | ✅ |
| `certifi` | 2024.8.30 | ✅ |
| `charset-normalizer` | 3.3.2 | ✅ |

## 2. SDK Cloudflare Python Workers

### Paquetes oficiales requeridos

| Paquete | Versión | Tipo | Propósito |
|---------|---------|------|-----------|
| `workers-py` | `>=1.90` | **runtime** | SDK oficial: `workers.asgi`, `workers.kv`, `workers.d1`, `workers.ai` |
| `workers-runtime-sdk` | `>=1.90` | **dev** | Tipos y utilidades para desarrollo local |

### Historial relevante `workers-py`

- **v1.90** (dic 2024): Primera versión estable con `workers.asgi` incluido
- **v1.91+** (ene 2025+): Correcciones de compatibilidad Pyodide, mejoras en D1/KV bindings
- **Actual (2025)**: `workers-py >= 1.95` recomendado

### Verificación de disponibilidad

```bash
# En entorno con uv/pip:
uv pip index versions workers-py
# Debe mostrar >= 1.90 disponible
```

## 3. requirements.txt CORREGIDO

```text
# Cloudflare Python Workers compatible dependencies
# SDK oficial Cloudflare
workers-py>=1.95
workers-runtime-sdk>=1.95

# Framework
fastapi==0.115.0
starlette==0.37.2

# Validación y settings
pydantic==2.10.6
pydantic-settings==2.7.1

# ORM (solo modo async + dialecto custom D1)
sqlalchemy==2.0.25

# Utilidades
email-validator==2.2.0
python-multipart==0.0.9
typing-extensions==4.12.2
anyio==4.5.2
sniffio==1.3.1
idna==3.10
certifi==2024.8.30
charset-normalizer==3.3.2
```

## 4. pyproject.toml CORREGIDO

```toml
[project]
name = "nexuscommerceia"
version = "0.1.0"
description = "Nexus Affiliate Commerce AI - Cloudflare Python Workers"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    # SDK oficial Cloudflare Python Workers
    "workers-py>=1.95",
    "workers-runtime-sdk>=1.95",
    
    # Framework
    "fastapi == 0.115.0",
    "starlette == 0.37.2",
    
    # Validación y settings
    "pydantic == 2.10.6",
    "pydantic-settings == 2.7.1",
    
    # ORM (solo modo async + dialecto custom D1)
    "sqlalchemy == 2.0.25",
    
    # Utilidades
    "email-validator == 2.2.0",
    "python-multipart == 0.0.9",
    "typing-extensions == 4.12.2",
    "anyio == 4.5.2",
    "sniffio == 1.3.1",
    "idna == 3.10",
    "certifi == 2024.8.30",
    "charset-normalizer == 3.3.2",
]

[dependency-groups]
dev = [
    "pytest == 8.3.0",
    "pytest-asyncio == 0.23.0",
    "httpx == 0.27.0",
]

[tool.pywrangler]
entry-point = "workers_entry.py:Default"
compatibility-flags = ["python_workers", "global_navigator"]

[tool.uv]
dev-dependencies = [
    "pytest == 8.3.0",
    "pytest-asyncio == 0.23.0",
    "httpx == 0.27.0",
]

[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

**Notas importantes:**
- `workers-py` y `workers-runtime-sdk` van en `dependencies` (runtime), no en `dev-dependencies`
- `workers-runtime-sdk` se incluye en runtime porque el Worker lo necesita para tipos en tiempo de ejecución
- `dev` dependency-group es para tests locales únicamente

## 5. Módulos del backend - Clasificación de compatibilidad

| Módulo | Estado | Comentario |
|--------|--------|------------|
| `backend/app/main.py` | ✅ Compatible | FastAPI estándar |
| `backend/app/core/config.py` | ✅ Compatible | Pydantic Settings |
| `backend/app/core/crypto.py` | ✅ Compatible | Usa Web Crypto API nativo |
| `backend/app/core/database_d1.py` | ⚠️ Adaptado | Dialecto custom para D1 (ya implementado) |
| `backend/app/core/http_client.py` | ⚠️ Adaptado | Usa `pyfetch` / `workers.fetch` nativo |
| `backend/app/core/rate_limit_kv.py` | ✅ Compatible | Usa `workers.kv` binding |
| `backend/app/services/auth.py` | ✅ Compatible | Async, usa crypto nativo |
| `backend/app/api/v1/endpoints/auth.py` | ✅ Compatible | FastAPI estándar |
| `backend/app/integrations/pey_adapter.py` | ⚠️ Adaptado | Migrado a `fetch_client` (pyfetch) |
| `backend/app/services/ollama.py` | ❌ Incompatible | Ollama local no existe en Workers; usar Workers AI binding |
| `backend/app/api/v1/endpoints/ollama.py` | ❌ Incompatible | Endpoint debe desactivarse o redirigir a Workers AI |

## 6. Decisiones de arquitectura

1. **`workers-py` en runtime dependencies** — El Worker ejecutado en Cloudflare necesita importar `workers.asgi`, `workers.kv`, etc.
2. **`workers-runtime-sdk` en runtime dependencies** — Proporciona tipos TypeScript/Python para bindings D1, KV, AI
3. **No usar `pip install -r requirements.txt` en CI** — Usar `uv sync` + `pywrangler build`
4. **SQLAlchemy solo como referencia de tipos** — El dialecto D1 custom (`database_d1.py`) traduce a SQL crudo para D1 binding
5. **Ollama endpoint desactivado** — No hay Ollama en Workers; usar Workers AI binding (`@cf/meta/llama-3-8b-instruct`)