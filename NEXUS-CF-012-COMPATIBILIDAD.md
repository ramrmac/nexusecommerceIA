# NEXUS-CF-012-COMPATIBILIDAD

## Clasificación de compatibilidad del backend con Cloudflare Python Workers

### COMPATIBLE_VERIFICADA

| Módulo | Estado | Comentario |
|--------|--------|------------|
| `backend/app/main.py` | ✅ | FastAPI estándar, factory `create_app()`, lifespan con bindings D1/KV/AI |
| `backend/app/core/config.py` | ✅ | Pydantic Settings, variables de entorno |
| `backend/app/core/crypto.py` | ✅ | Web Crypto API (PBKDF2-SHA256, JWT HS256), reemplaza bcrypt |
| `backend/app/core/database_d1.py` | ✅ | Dialecto SQLAlchemy custom para D1, transacciones `db.batch()` |
| `backend/app/core/database.py` | ✅ | Wrapper de compatibilidad, imports lazy para evitar ciclo circular |
| `backend/app/core/http_client.py` | ✅ | `pyfetch` nativo de Workers, fallback httpx solo desarrollo |
| `backend/app/core/rate_limit_kv.py` | ✅ | Usa binding KV (`kv.get`, `kv.put`) |
| `backend/app/core/rate_limit.py` | ✅ | Wrapper `CompatLimiter` sobre `KVRateLimiter` |
| `backend/app/services/auth.py` | ✅ | Totalmente async (`await` en todas las funciones crypto) |
| `backend/app/api/v1/endpoints/auth.py` | ✅ | Adaptado a auth service async, `OAuth2PasswordBearer` |
| `backend/app/api/v1/router.py` | ✅ | Router FastAPI estándar con prefijos `/api/v1` |
| `backend/app/models/base_d1.py` | ✅ | UUID como BLOB(16), timestamps TEXT ISO 8601, soft delete |

### COMPATIBLE_CON_LIMITACIONES

| Módulo | Estado | Limitación | Mitigación |
|--------|--------|------------|------------|
| SQLAlchemy ORM | ⚠️ | No usa engine async estándar; requiere dialecto custom | `database_d1.py` traduce SQLAlchemy Core → SQL crudo para D1 |
| Modelos SQLAlchemy | ⚠️ | `PG_UUID` incompatible con D1 | `base_d1.py` con `UUIDType()` → `LargeBinary(16)` |
| Transacciones | ⚠️ | D1 soporta `db.batch()` atómico | `D1Transaction` implementado con `batch()` |
| httpx (runtime) | ⚠️ | Puede fallar en Workers sin backend compatible | Sustituido por `pyfetch` en `http_client.py` |

### INCOMPATIBLE (desactivadas o sustituidas)

| Módulo/Dependencia | Estado | Motivo | Sustituto |
|--------------------|--------|--------|-----------|
| `bcrypt` / `passlib` | ❌ | Extensión C nativa, no compila en Pyodide | `WebCryptoHash` (PBKDF2-SHA256 vía Web Crypto API) |
| `slowapi` | ❌ | Rate limiting en memoria local | `KVRateLimiter` (binding KV de Cloudflare) |
| `aiosqlite` | ❌ | Extensión C SQLite | D1 binding nativo vía `workers.d1` |
| `asyncpg` | ❌ | Extensión C PostgreSQL | No usado (D1 es el destino) |
| `uvicorn` | ❌ | Servidor ASGI nativo | `workers.asgi.entrypoint` (runtime de Workers) |
| `alembic` | ❌ | No funciona contra binding D1 | Migraciones SQL versionadas en `scripts/migrations/` |
| `httpx` (runtime) | ⚠️ | Posibles fallos en Workers | `pyfetch` nativo |
| Ollama local | ❌ | No disponible en Cloudflare Workers | Workers AI binding `@cf/meta/llama-3-8b-instruct` |

### PENDIENTE_DE_PRUEBA

| Módulo | Estado | Comentario |
|--------|--------|------------|
| `backend/app/integrations/pey_adapter.py` | ⚠️ | Migrado a `fetch_client` (pyfetch); requiere prueba real con binding KV/D1 |
| `backend/app/api/v1/endpoints/payments.py` | ⚠️ | Endpoints de pagos Pey; requiere validación con secretos configurados |
| `backend/app/api/v1/endpoints/ollama.py` | ⚠️ | Debe redirigir a Workers AI binding en lugar de Ollama local |

---

## Endpoints y rutas

### Rutas API bajo `/api/v1` (conservadas)

| Prefijo | Módulo | Estado |
|---------|--------|--------|
| `/api/v1/auth` | `auth.py` | ✅ Compatible |
| `/api/v1/agents` | `agents.py` | ✅ Compatible |
| `/api/v1/approvals` | `approvals.py` | ✅ Compatible |
| `/api/v1/health` | `health.py` | ✅ Compatible |
| `/api/v1/market` | `market.py` | ✅ Compatible |
| `/api/v1/offers` | `offers.py` | ✅ Compatible |
| `/api/v1/ollama` | `ollama.py` | ⚠️ Pendiente (Workers AI) |
| `/api/v1/payments` | `payments.py` | ⚠️ Pendiente (Pey/CoDi) |
| `/api/v1/products` | `products.py` | ✅ Compatible |
| `/api/v1/products_market` | `products_market.py` | ✅ Compatible |
| `/api/v1/sales` | `sales.py` | ✅ Compatible |
| `/api/v1/webhooks` | `webhooks.py` | ✅ Compatible |
| `/api/v1/workflows` | `workflows.py` | ✅ Compatible |
| `/api/v1/workspaces` | `workspaces.py` | ✅ Compatible |

---

## Frontend y rutas SPA

| Ruta | Destino | Estado |
|------|---------|--------|
| `/` | Frontend React (Static Assets) | ✅ |
| `/login` | Frontend React (SPA fallback) | ✅ |
| `/dashboard` | Frontend React (SPA fallback) | ✅ |
| `/products` | Frontend React (SPA fallback) | ✅ |
| `/campaigns` | Frontend React (SPA fallback) | ✅ |
| `/api/v1/*` | FastAPI backend (Worker) | ✅ |

El frontend utiliza rutas relativas `/api/v1` (configurado en `vite.config.ts` con `VITE_API_BASE_URL=/api/v1` en build de producción). No hay referencias a `localhost:8000` en producción.

---

## Binding D1

| Aspecto | Estado | Comentario |
|---------|--------|------------|
| Binding `DB` | ✅ Configurado en `wrangler.toml` | `database_id = "6d1bbcdd-ec6a-439b-863a-dec229180aac"` |
| Esquema D1 | ✅ `scripts/migrations/0001_initial_schema.sql` | 20+ tablas con FKs, índices, tipos BLOB/TEXT |
| Acceso desde Workers | ✅ Vía `workers_entry.py` → `create_app(d1_database=DB)` | Lifespan inicializa `init_db_d1(DB)` |
| Transacciones | ✅ `D1Transaction` con `db.batch()` | Atómico en D1 |
| Consultas | ✅ `D1Dialect` traduce SQLAlchemy Core → SQL crudo | Compatible con D1 |

---

## Binding KV

| Aspecto | Estado | Comentario |
|---------|--------|------------|
| Binding `RATE_LIMIT_KV` | ✅ Configurado | `id = "10e2c13940624328ac83b586b2fec6cc"` |
| Rate limiting | ✅ `KVRateLimiter` usa `kv.get`/`kv.put` | Almacena contadores con `expiration_ttl` |

---

## Binding AI

| Aspecto | Estado | Comentario |
|---------|--------|------------|
| Binding `AI` | ✅ Configurado | Modelo `@cf/meta/llama-3-8b-instruct` |
| Ollama local | ❌ Desactivado | No disponible en Workers; usar Workers AI |

---

## Riesgos conocidos

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| `workers-asgi` no importable | Alta (error original) | Worker no arranca | `workers-py>=1.95` en dependencias + `pywrangler build` |
| SQLAlchemy ORM complejas fallan | Media | Algunos endpoints pueden fallar | Probar cada endpoint crítico; fallback a SQL raw si necesario |
| D1 límites plan gratuito | Media | Escrituras/lecturas diarias | Monitorear uso; optimizar consultas |
| KV rate limiting falla | Baja | Sin rate limiting | Health check `/health/kv` recomendado |
| Workers AI límites | Baja | IA limitada | Fallback controlado, no bloqueante |