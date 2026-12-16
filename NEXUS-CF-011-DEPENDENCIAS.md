# NEXUS-CF-011-DEPENDENCIAS

> Análisis de compatibilidad de dependencias para Cloudflare Python Workers (Pyodide).

---

## 1. Conflicto Crítico: FastAPI + Starlette

**Estado actual**:
```text
fastapi==0.168.1
starlette==0.38.6
```

**Problema**: FastAPI 0.168.1 requiere `starlette>=1.6.0,<2.0.0`. Starlette 0.38.6 es de 2021 y no tiene la API que FastAPI 0.168+ espera.

**Solución**: Actualizar Starlette a versión compatible con FastAPI 0.168.x.

---

## 2. Matriz de Compatibilidad Pyodide / Python Workers

| Paquete | Versión Actual | Compatible Pyodide | Versión Recomendada | Notas |
|---------|----------------|---------------------|---------------------|-------|
| **fastapi** | 0.168.1 | ✅ 0.109+ | **0.115.0** | Última compatible con Python 3.11 en Pyodide; 0.168+ puede tener dependencias nativas |
| **starlette** | 0.38.6 | ✅ 0.27+ | **0.37.2** | Compatible con FastAPI 0.115.x |
| **pydantic** | 2.14.4 | ✅ 2.x | **2.10.6** | Core puro Python, funciona bien |
| **pydantic-settings** | 2.16.4 | ✅ 2.x | **2.7.1** | Funciona |
| **sqlalchemy** | 2.0.32 | ⚠️ Parcial | **2.0.25** | ORM OK; engine async requiere dialecto custom (ya implementado) |
| **alembic** | 1.13.1 | ❌ No | **Eliminar** | No funciona contra binding D1; usar migraciones SQL versionadas |
| **httpx** | 0.28.1 | ⚠️ Parcial | **Eliminar en prod** | En Workers usar `pyfetch` (stdlib `pyfetch` module) |
| **email-validator** | 2.2.0 | ✅ | 2.2.0 | Funciona |
| **python-multipart** | 0.0.20 | ✅ | 0.0.9 | Funciona |
| **typing-extensions** | 4.12.2 | ✅ | 4.12.2 | Stdlib backport |
| **anyio** | 4.4.0 | ✅ | 4.5.2 | Requerido por FastAPI/Starlette |
| **sniffio** | 1.3.1 | ✅ | 1.3.1 | Detección async runtime |
| **idna** | 3.10 | ✅ | 3.10 | Encoding IDNA |
| **certifi** | 2024.8.30 | ✅ | 2024.8.30 | CA bundle |
| **charset-normalizer** | 3.3.2 | ✅ | 3.3.2 | Charset detection |
| **bcrypt** | Excluido | ❌ | **Eliminar** | Nativo - no compila en Pyodide |
| **python-jose** | Excluido | ❌ | **Eliminar** | Crypto nativa |
| **passlib** | Excluido | ❌ | **Eliminar** | Depende de bcrypt |
| **greenlet** | Excluido | ❌ | **Eliminar** | Requerido por SQLAlchemy sync |
| **slowapi** | Excluido | ❌ | **Eliminar** | Rate limit en memoria local |
| **uvicorn** | No listado | ❌ | **Eliminar** | Server ASGI, no necesario (Workers provee runtime) |

---

## 3. Dependencias FALTANTES para Workers

| Paquete | Propósito | Fuente |
|---------|-----------|--------|
| `pyfetch` | HTTP client nativo en Workers (reemplaza httpx) | Built-in en Pyodide/Workers |
| `cloudflare` | Type stubs / bindings para D1, KV, AI | `pip install cloudflare` (solo type hints) |

---

## 4. requirements.txt CORREGIDO (para Pyodide/Python Workers)

```text
# Cloudflare Python Workers - Dependencias compatibles
# Generado para NEXUS-CF-011

# Framework
fastapi==0.115.0
starlette==0.37.2

# Validación y settings
pydantic==2.10.6
pydantic-settings==2.7.1

# ORM (solo como referencia de tipos; runtime usa dialecto D1 custom)
sqlalchemy==2.0.25

# HTTP saliente en Workers (pyfetch es built-in, esto es para type hints)
# httpx eliminado - usar pyfetch en http_client.py

# Utilidades
email-validator==2.2.0
python-multipart==0.0.9
typing-extensions==4.12.2
anyio==4.5.2
sniffio==1.3.1
idna==3.10
certifi==2024.8.30
charset-normalizer==3.3.2

# Type hints para bindings Cloudflare (solo desarrollo)
# cloudflare==2.17.0  # opcional, solo para type checking local
```

**NOTA**: `alembic` eliminado. Las migraciones se gestionan como archivos SQL versionados en `scripts/migrations/`.

---

## 5. pyproject.toml ACTUALIZADO para Python Workers

```toml
[project]
name = "nexuscommerceia"
version = "0.1.0"
description = "Nexus Affiliate Commerce AI - Cloudflare Python Workers"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "fastapi == 0.115.0",
    "starlette == 0.37.2",
    "pydantic == 2.10.6",
    "pydantic-settings == 2.7.1",
    "sqlalchemy == 2.0.25",
    "email-validator == 2.2.0",
    "python-multipart == 0.0.9",
    "typing-extensions == 4.12.2",
    "anyio == 4.5.2",
    "sniffio == 1.3.1",
    "idna == 3.10",
    "certifi == 2024.8.30",
    "charset-normalizer == 3.3.2",
]

[tool.pywrangler]
# Configuración para pywrangler (empaquetado Python Workers)
entry-point = "workers_entry.py:Default"
compatibility-flags = ["python_workers", "global_navigator"]

[tool.uv]
# uv para resolución de dependencias reproducible
dev-dependencies = [
    "pytest==8.3.0",
    "pytest-asyncio==0.23.0",
    "httpx==0.27.0",  # solo tests locales
]

[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"
```

---

## 6. Módulos Afectados por Cambios de Dependencias

| Módulo | Impacto | Acción Requerida |
|--------|---------|------------------|
| `backend/app/services/auth.py` | Usa `asyncio.get_event_loop()` hacks | Reescribir como async nativo usando `jwt_handler`/`hash_handler` async |
| `backend/app/core/http_client.py` | Fallback a `httpx` | Eliminar fallback httpx; usar solo `pyfetch` |
| `backend/app/api/v1/endpoints/auth.py` | `OAuth2PasswordBearer` + sync `decode_token` | Adaptar a async; `Depends` con async functions |
| `backend/app/api/v1/endpoints/payments.py` | Llamadas a Pey API via httpx | Migrar a `fetch_client` (pyfetch) |
| `backend/app/integrations/pey_adapter.py` | HTTP a Pey | Migrar a pyfetch |
| `backend/app/services/ollama.py` | Cliente Ollama local | **Eliminar/Desactivar** - no hay Ollama en Workers; usar Workers AI binding |
| Tests (`backend/tests/`) | Usan httpx, pytest-asyncio | Actualizar fixtures para Workers runtime |

---

## 7. Riesgos Funcionales Identificados

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| SQLAlchemy ORM queries complejas fallen en dialecto D1 custom | Alta | Alto | Probar cada endpoint crítico; fallback a SQL raw donde falle |
| JWT async en middleware sync | Media | Medio | Hacer `get_current_user` async; FastAPI lo soporta nativamente |
| Rate limiting KV no inicializado | Baja | Medio | Verificar binding `RATE_LIMIT_KV` en wrangler.toml |
| Workers AI (Ollama replacement) no disponible en plan gratis | Media | Bajo | Documentar límite; fallback a respuestas mock |
| `python-multipart` parsing de archivos grandes | Baja | Bajo | Workers límite 100MB request; documentar |

---

## 8. Decisiones Arquitectónicas de Dependencias

1. **NO usar SQLAlchemy engine async real** → Mantener dialecto custom `database_d1.py` que traduce SQLAlchemy Core → SQL crudo para D1
2. **NO usar Alembic** → Migraciones como archivos SQL numerados en `scripts/migrations/`
3. **NO usar httpx en producción** → `pyfetch` nativo via `backend/app/core/http_client.py`
4. **NO usar bcrypt/passlib** → `WebCryptoHash` (PBKDF2-SHA256 via Web Crypto API) ya implementado en `crypto.py`
5. **NO usar python-jose** → `WebCryptoJWT` (HS256 via Web Crypto API) ya implementado en `crypto.py`
6. **NO usar uvicorn** → `workers.asgi.entrypoint` ya configurado
7. **Ollama local → Workers AI** → Binding `AI` en wrangler.toml; modelo `@cf/meta/llama-3-8b-instruct`

---

## 9. Próximos Pasos

1. Actualizar `requirements.txt` y `pyproject.toml` con versiones compatibles
2. Eliminar `alembic` y carpeta `backend/migrations/` vacía
3. Reescribir `auth.py` service como fully async
4. Migrar `http_client.py` a solo `pyfetch`
5. Migrar `pey_adapter.py` a `pyfetch`
6. Desactivar/eliminar `ollama.py` service y endpoint
7. Probar importación completa en `pywrangler` local