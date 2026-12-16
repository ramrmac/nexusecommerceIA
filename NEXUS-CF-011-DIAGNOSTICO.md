# NEXUS-CF-011-DIAGNOSTICO

> Auditoría completa del repositorio Nexus Affiliate Commerce AI para migración a Cloudflare Python Workers.

---

## 1. Ubicación de Frontend y Backend

| Componente | Ruta |
|------------|------|
| Frontend (React + TypeScript + Vite) | `src/`, `index.html`, `vite.config.ts`, `package.json` |
| Build de salida | `dist/` (ya generado) |
| Backend (FastAPI) | `backend/app/` |
| Punto de entrada FastAPI | `backend/app/main.py` → `create_app()` / `get_app()` |
| Punto de entrada Worker | `workers_entry.py` |
| Configuración Wrangler | `wrangler.toml` |
| Configuración Pages Functions (legacy/proxy) | `functions/api/[[path]].js` |

---

## 2. requirements.txt

```text
# Cloudflare Python Workers compatible dependencies
# Excluye: uvicorn, aiosqlite, asyncpg, bcrypt, python-jose, passlib, greenlet, slowapi
# Incluye: fastapi, starlette, pydantic, pydantic-settings, sqlalchemy, alembic, httpx, email-validator

fastapi==0.168.1
starlette==0.38.6
pydantic==2.14.4
pydantic-settings==2.16.4
sqlalchemy==2.0.32
alembic==1.13.1
httpx==0.28.1
email-validator==2.2.0
python-multipart==0.0.20
typing-extensions==4.12.2
anyio==4.4.0
sniffio==1.3.1
idna==3.10
certifi==2024.8.30
charset-normalizer==3.3.2
```

**Problema crítico**: `fastapi==0.168.1` requiere `starlette>=1.6.0`, pero se tiene `starlette==0.38.6`. Esto causa fallo en `pip install`.

---

## 3. pyproject.toml

Existe en raíz (`pyproject.toml`) con configuración Poetry, pero:
- No está configurado para Python Workers / Pyodide
- No define `tool.pywrangler` ni metadatos de Workers
- El `[build-system]` usa `poetry.core.masonry.api` que no es compatible con el empaquetado de Workers

---

## 4. wrangler.toml / wrangler.jsonc

Solo existe `wrangler.toml`. No hay `wrangler.jsonc`.

**Problemas detectados**:
1. Campo inválido `[python]` en top-level → warning "Unexpected fields found in top-level field: python"
2. Comando de build incorrecto: `pip install -r requirements.txt && python -m compileall backend`
3. `database_id = "xxx"` placeholder - debe reemplazarse con el ID real de la D1 creada por el usuario
4. KV y AI bindings con placeholders
5. Falta `run_worker_first = true` para SPA fallback correcto

---

## 5. Configuración de Vite

Archivo: `vite.config.ts`

- `base: '/'` ✓
- Proxy dev: `/api` → `http://localhost:8000` (solo desarrollo)
- Build output: `dist/` ✓
- Manual chunks configurados (vendor, charts, ui) ✓

**En GitHub Actions** se sobrescribe: `VITE_API_BASE_URL=/api/v1 npm run build`

---

## 6. Punto de entrada real de FastAPI

`backend/app/main.py`:
- `create_app(d1_database, rate_limit_kv, ai_binding)` → fábrica principal
- `get_app(...)` → alias para Workers
- Lifespan con inicialización crypto, DB D1, rate limiter, AI binding
- Health checks: `/health`, `/health/db`
- Router API v1 en `/api/v1`

`workers_entry.py`:
- Importa `create_app` desde `backend.app.main`
- Bindings globales `DB`, `RATE_LIMIT_KV`, `AI` (inyectados por Workers)
- `Default = asgi.entrypoint(app)` → adaptador ASGI oficial

---

## 7. Inicialización de SQLAlchemy

**Dos capas coexisten**:

1. **`backend/app/core/database.py`** → Wrapper de compatibilidad que re-exporta desde `database_d1.py`
   - `engine = None`, `AsyncSessionLocal = None` (placeholders)
   - `get_db()`, `init_db()`, `close_db()` → delegados a D1

2. **`backend/app/core/database_d1.py`** → Implementación real para D1
   - `D1Dialect`, `D1AsyncEngine`, `D1Connection`, `D1Transaction` → dialecto/engine custom
   - `D1SessionFactory` → factory de sesiones AsyncSession
   - `_create_tables_d1()` → CREATE TABLE vía SQL directo en D1
   - Variables globales: `D1SessionLocal`, `D1Engine`, `D1_DB`

**Problema**: Los modelos usan `sqlalchemy.dialects.postgresql.UUID` pero D1 es SQLite-compatible (UUIDs como BLOB).

---

## 8. Modelos y Relaciones

Archivos en `backend/app/models/`:
- `base.py` → `BaseModel` con `UUIDMixin` (usa `PG_UUID`) + `TimestampMixin` + `SoftDeleteMixin`
- `user.py` → User, Workspace, user_workspace (M2M), ApiKey
- `sales.py` → Campaign, Lead, LandingPage, Funnel, Approval, Contact
- `payment.py` → Transaction, WebhookEvent, Reconciliation
- `offer.py`, `product.py`, `market.py`, `workflow.py`, `agent.py`, `conversation.py`, `analytics.py`, `approval.py`, `audit.py`, `research.py`

**Relaciones clave**:
- User ↔ Workspace (M2M via user_workspace)
- Workspace → Campaign, Lead, Transaction, etc. (FK workspace_id)
- Campaign → LandingPage, Funnel
- Transaction → Workspace, Reconciliation

**Incompatibilidad**: `PG_UUID(as_uuid=True)` no funciona en D1/SQLite. D1 usa `BLOB` para UUIDs (16 bytes).

---

## 9. Migraciones Alembic

- **NO EXISTE** `alembic.ini`
- Carpeta `backend/migrations/` **vacía** (solo `__pycache__/`)
- No hay migraciones versionadas
- El esquema D1 se define en `scripts/d1_schema.sql` (SQL plano)

---

## 10. Variables de Entorno y Secretos

| Archivo | Contenido |
|---------|-----------|
| `.env` | Desarrollo local con `VITE_API_BASE_URL=http://localhost:8000/api/v1`, claves PEY de prueba |
| `.env.production` | Solo `DB_PASSWORD` y `POSTGRES_PASSWORD` (legacy PostgreSQL) |
| `.env.example` | Template solo para VITE_* (sin secretos reales) |
| `wrangler.toml [vars]` | Variables no secretas para Worker |
| GitHub Actions secrets | `SECRET_KEY`, `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_WEBHOOK_SECRET`, `PEY_WEBHOOK_PUBLIC_URL`, `CF_API_TOKEN`, `CF_ACCOUNT_ID` |

**En `config.py`**: `SECRET_KEY` tiene default inseguro (`dev-secret-key-change-in-production-min-32-chars`)

---

## 11. Configuración de Autenticación

- JWT HS256 via `crypto.py` → `WebCryptoJWT` (Web Crypto API en Workers, HMAC local)
- Password hash: `WebCryptoHash` → PBKDF2-SHA256 (Web Crypto API / hashlib local)
- `auth.py` service usa hacks `asyncio.get_event_loop()` para llamar crypto async desde código sync
- OAuth2PasswordBearer en `/api/v1/auth/login`
- Roles: `admin`, `operator`, `viewer`
- Demo mode: token con `is_demo=true`

---

## 12. Dependencias Incompatibles con Pyodide / Python Workers

| Dependencia | Estado | Comentario |
|-------------|--------|------------|
| `fastapi==0.168.1` | ⚠️ Requiere starlette>=1.6.0 | Conflicto con starlette 0.38.6 |
| `starlette==0.38.6` | ❌ Incompatible | Demasiado viejo para FastAPI 0.168+ |
| `sqlalchemy==2.0.32` | ⚠️ Parcial | ORM funciona pero engine async no; dialecto custom necesario |
| `alembic==1.13.1` | ❌ Incompatible | No puede ejecutar migraciones contra binding D1 |
| `pydantic==2.14.4` | ✅ Compatible | Funciona en Pyodide |
| `pydantic-settings==2.16.4` | ✅ Compatible | Funciona en Pyodide |
| `httpx==0.28.1` | ⚠️ Parcial | Requiere `httpx[http2]` o backend compatible; en Workers usar `pyfetch` |
| `python-multipart==0.0.20` | ✅ Compatible | Parseo multipart |
| `email-validator==2.2.0` | ✅ Compatible | Validación email |
| `bcrypt` | ❌ Excluido | Nativo, no funciona en Pyodide |
| `python-jose` | ❌ Excluido | Crypto nativa |
| `passlib` | ❌ Excluido | Dependencia de bcrypt |
| `greenlet` | ❌ Excluido | Requerido por SQLAlchemy sync, no en async |
| `slowapi` | ❌ Excluido | Rate limiting basado en memoria local |

**Falta en requirements.txt**: `pyfetch` (para HTTP en Workers), `uv` / `pywrangler` (tooling).

---

## 13. Uso de Archivos Locales, SQLite, Sockets, Subprocess, Threading, Bibliotecas Nativas

| Patrón | Ubicación | Compatible Workers |
|--------|-----------|-------------------|
| SQLite local (`backend/nexus.db`) | Desarrollo/local | ❌ No en Workers |
| `sqlite3` stdlib | `scripts/import_to_d1.py` (solo migración) | ✅ Solo scripts offline |
| `asyncio` event loop hacks | `backend/app/services/auth.py` | ⚠️ Funciona pero no idiomático |
| `subprocess` | No detectado en código backend | - |
| `threading` | No detectado | - |
| Archivos locales (`CVA_VAULT_PATH`) | `config.py` | ❌ No en Workers |
| `httpx.AsyncClient` | `backend/app/core/http_client.py` (fallback) | ⚠️ Solo fallback local |

---

## 14. Referencias a localhost

| Archivo | Referencia |
|---------|------------|
| `vite.config.ts` | `proxy: { '/api': { target: 'http://localhost:8000' } }` (solo dev) |
| `.env` | `VITE_API_BASE_URL=http://localhost:8000/api/v1` |
| `.env` | `PEY_SUCCESS_URL=http://localhost:5174/...` |
| `.env` | `PEY_BACK_URL=http://localhost:5174/...` |
| `functions/api/[[path]].js` | `BACKEND_URL = env.BACKEND_URL || 'https://nexus-api.up.railway.app'` |

**En producción (GitHub Actions)**: `VITE_API_BASE_URL=/api/v1` sobrescribe correctamente.

---

## 15. Integración Actual/Pendiente con D1

- **Ya implementado**: `database_d1.py` con dialecto custom, `_create_tables_d1()`, session factory
- **Binding en wrangler.toml**: `[[d1_databases]] binding = "DB", database_name = "nexus-db"`
- **Esquema SQL**: `scripts/d1_schema.sql` (completo, con índices y FKs)
- **Importador probado**: `scripts/import_to_d1.py` → genera `scripts/d1_import_test.sql`
- **Verificador**: `scripts/verify_d1_import.py`
- **Pendiente**: `database_id` real en wrangler.toml, migraciones versionadas, validación end-to-end en D1 real

---

## 16. Conflicto: Functions/Pages Proxy vs Python Workers

Existe `functions/api/[[path]].js` que hace proxy a backend externo (Railway/Fly.io). **Esto es incompatible** con la arquitectura Python Workers donde el backend corre en el mismo Worker. Debe eliminarse o desactivarse.

---

## 17. Resumen de Bloqueadores para Despliegue

| # | Bloqueador | Severidad |
|---|------------|-----------|
| 1 | `starlette==0.38.6` incompatible con `fastapi==0.168.1` | 🔴 Crítico |
| 2 | Campo `[python]` inválido en `wrangler.toml` | 🔴 Crítico |
| 3 | Comando build `pip install...` incorrecto para Workers | 🔴 Crítico |
| 4 | No hay `alembic.ini` ni migraciones versionadas | 🟡 Alto |
| 5 | Modelos usan `PG_UUID` incompatible con D1 | 🟡 Alto |
| 6 | `database_id` placeholder en wrangler.toml | 🟡 Alto |
| 7 | `functions/api/[[path]].js` proxy legacy activo | 🟡 Alto |
| 8 | Auth service usa hacks asyncio.sync | 🟢 Medio |
| 9 | No hay `pyfetch` en dependencias para HTTP saliente | 🟢 Medio |
| 10 | `httpx` puede fallar en Workers sin backend compatible | 🟢 Medio |