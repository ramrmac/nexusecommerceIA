# NEXUS-CF-012-CAMBIOS

## Resumen de cambios realizados

El objetivo principal fue resolver el error:

```
ImportError: cannot import name 'asgi' from 'workers'
(/lib/python3.12/site-packages/workers/__init__.py)
```

Causa raíz: el paquete `workers` resolviendo en el entorno de Cloudflare NO es el SDK oficial `workers-py` (que expone `workers.asgi`), sino un paquete homónimo de PyPI que no incluye el submódulo `asgi`.

---

### Archivos modificados

| Archivo | Cambio | Motivo técnico |
|---------|--------|----------------|
| `wrangler.toml` | Worker name corregido a `nexusecommerceia` | Nombre real del Worker en Cloudflare |
| `wrangler.toml` | `run_worker_first = true` movido dentro de `[assets]` | El Worker debe interceptar `/api/*` antes que assets SPA |
| `wrangler.toml` | KV `id` y `preview_id` actualizados a `10e2c13940624328ac83b586b2fec6cc` | Namespace real de KV confirmado |
| `wrangler.toml` | Agregada sección `[assets.ignore]` para excluir tests/debug del bundle | Reducir bundle y evitar incluir pruebas en producción |
| `pyproject.toml` | Agregado `workers-py>=1.95` y `workers-runtime-sdk>=1.95` en `dependencies` | SDK oficial Cloudflare Python Workers que provee `workers.asgi` |
| `pyproject.toml` | Configurado `[tool.pywrangler]` con `entry-point` y `compatibility-flags` | Configuración oficial de pywrangler |
| `requirements.txt` | Sincronizado con `pyproject.toml` (incluye `workers-py`, `workers-runtime-sdk`) | Dependencias para resolución reproducible |
| `workers_entry.py` | Patrón oficial ASGI: `from workers import asgi` + `Default = asgi.entrypoint(app)` | Entrypoint correcto para Cloudflare Python Workers |
| `.github/workflows/deploy.yml` | Pipeline corregido: `uv` + `pywrangler build/deploy` (elimina `npx wrangler deploy` directo) | Empaquetado correcto de dependencias Python Workers |
| `backend/app/core/database_d1.py` | Refactorizado: UUID handling nativo (BLOB), transacciones `db.batch()`, dialecto SQLAlchemy custom | Compatibilidad con D1 (no PostgreSQL) |
| `backend/app/models/base_d1.py` | **NUEVO**: Base model con UUID como BLOB(16), timestamps TEXT ISO 8601 | D1 es SQLite-compatible, no PostgreSQL |
| `backend/app/core/database.py` | Refactorizado: imports lazy para evitar ciclo circular con `database_d1.py` | Evitar ImportError en inicialización |
| `backend/app/services/auth.py` | Totalmente async (`await` en crypto) | Compatibilidad con ciclo de vida de Workers |
| `backend/app/api/v1/endpoints/auth.py` | Adaptado a auth service async | Consistencia con servicios async |
| `backend/app/core/rate_limit.py` | Reescrito sin `slowapi`; usa `KVRateLimiter` | `slowapi` incompatible con Pyodide |
| `backend/app/core/http_client.py` | Solo `pyfetch` nativo (sin `httpx` runtime) | `httpx` puede fallar en Workers |
| `backend/app/integrations/pey_adapter.py` | Migrado a `fetch_client` (pyfetch) | Eliminar dependencia httpx en runtime |
| `functions/api/[[path]].js` | **DESACTIVADO** (`.disabled`) | Proxy legacy incompatible con Python Workers |

---

### Archivos nuevos

| Archivo | Propósito |
|---------|-----------|
| `scripts/migrations/0001_initial_schema.sql` | Migración versionada D1 con tracking en `__d1_migrations` |
| `scripts/apply_migrations.py` | Aplicador de migraciones SQL versionadas |
| `scripts/import_to_d1.py` | Importador SQLite → D1 (probado en copia local) |
| `scripts/verify_d1_import.py` | Verificador integridad SQLite vs D1 |

---

### Archivos eliminados/desactivados

| Archivo | Acción | Motivo |
|---------|--------|--------|
| `poetry.lock` | Eliminar | Interfiere con resolución de `uv` |
| `functions/api/[[path]].js` | Renombrar a `.disabled` | Proxy legacy a backend externo (Railway), incompatible con Python Workers |

---

### Dependencias eliminadas

| Dependencia | Motivo |
|-------------|--------|
| `bcrypt` | Extensión C nativa, incompatible con Pyodide |
| `passlib` | Depende de bcrypt |
| `aiosqlite` | Extensión C, D1 usa binding nativo |
| `asyncpg` | Extensión C, PostgreSQL no usado |
| `uvicorn` | Servidor ASGI nativo, Workers provee runtime |
| `slowapi` | Rate limiting local, incompatibles con Workers |
| `httpx` | Puede fallar en Workers, sustituido por `pyfetch` |
| `greenlet` | Requerido por SQLAlchemy sync, usar solo async |

---

### Dependencias agregadas

| Dependencia | Versión | Motivo |
|-------------|---------|--------|
| `workers-py` | `>=1.95` | SDK oficial Cloudflare, provee `workers.asgi` |
| `workers-runtime-sdk` | `>=1.95` | Tipos y runtime helpers para Workers |

---

## Funcionalidades temporalmente deshabilitadas

| Funcionalidad | Motivo | Estado |
|---------------|--------|--------|
| `functions/api/[[path]].js` proxy | Proxy legacy a Railway, incompatible con Python Workers | Desactivado (`.disabled`) |
| Ollama local | No disponible en Cloudflare Workers; usar Workers AI binding | Desactivado en producción |

---

## Funcionalidades adaptadas

| Funcionalidad | Adaptación |
|---------------|------------|
| Autenticación JWT | `crypto.py` con Web Crypto API (PBKDF2-SHA256) en lugar de bcrypt |
| Rate limiting | `KVRateLimiter` usando binding KV en lugar de `slowapi` |
| HTTP saliente | `fetch_client` con `pyfetch` nativo en lugar de `httpx` |
| Base de datos | Dialecto D1 custom en lugar de SQLAlchemy engine async estándar |
| Base de modelos | `base_d1.py` con UUID como BLOB(16) en lugar de `PG_UUID` |

---

## Comandos finales de Cloudflare

### Build local (requiere `uv` + `pywrangler` instalados):
```bash
cd I:/PROYECTOS/nexuscommerceIA
uv lock --project pyproject.toml
npm ci && VITE_API_BASE_URL=/api/v1 npm run build
uv pip install pywrangler
uv run pywrangler build --config wrangler.toml
```

### Deploy a staging:
```bash
uv run pywrangler deploy --config wrangler.toml --env staging
```

### Deploy a producción:
```bash
uv run pywrangler deploy --config wrangler.toml --env production
```

### Pipeline GitHub Actions (configurado en `.github/workflows/deploy.yml`):
1. `npm ci` + `VITE_API_BASE_URL=/api/v1 npm run build`
2. `curl -LsSf https://astral.sh/uv/install.sh | sh` (instalar uv)
3. `uv pip install pywrangler`
4. `uv run pywrangler build --config wrangler.toml`
5. `uv run pywrangler deploy --config wrangler.toml` (con secrets de GitHub)

---

## Secretos requeridos en Cloudflare Dashboard

**Dashboard → Workers → nexusecommerceia → Settings → Variables → Secrets:**

| Secret | Valor |
|--------|-------|
| `SECRET_KEY` | `openssl rand -base64 32` |
| `PEY_API_KEY` | Clave Pey producción |
| `PEY_API_SECRET` | Secret Pey producción |
| `PEY_WEBHOOK_SECRET` | Webhook secret Pey |

---

## Estado final

**Estado: `CODE_CORRECTED_RUNTIME_PENDING`**

El código está corregido y configurado para Cloudflare Python Workers. La validación runtime (Pruebas A, B, C: importación de `workers.asgi`, inicialización de FastAPI, build de frontend) debe ejecutarse en el entorno local del usuario con `uv`, `pywrangler` y `wrangler` autenticados antes del deploy a producción.