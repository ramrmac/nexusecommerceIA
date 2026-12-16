# NEXUS-CF-013-CAMBIOS

## Archivos modificados

| Archivo | Cambio | Motivo |
|---------|--------|--------|
| `wrangler.toml` | Eliminada sección `[assets.ignore]` (campo inválido) | Wrangler no soporta `assets.ignore`; genera advertencia |
| `pyproject.toml` | Agregado `workers-py>=1.95`, `workers-runtime-sdk>=1.95` en `dependencies`; configurado `[tool.pywrangler]` | SDK oficial Cloudflare para `workers.asgi` |
| `requirements.txt` | Sincronizado con `pyproject.toml` (incluye `workers-py`, `workers-runtime-sdk`) | Resolución reproducible de dependencias |
| `workers_entry.py` | Patrón oficial ASGI: `from workers import asgi` + `Default = asgi.entrypoint(app)` | Entrypoint correcto para Cloudflare Python Workers |
| `.github/workflows/deploy.yml` | Pipeline corregido: `uv` + `pywrangler build/deploy` (elimina `npx wrangler deploy` directo) | Empaquetado correcto de dependencias Python Workers |

## Archivos nuevos

| Archivo | Propósito |
|---------|-----------|
| `.wranglerignore` | Excluir archivos de prueba, debug y artefactos del bundle Python |
| `scripts/migrations/0001_initial_schema.sql` | Migración versionada D1 con tracking en `__d1_migrations` |
| `scripts/apply_migrations.py` | Aplicador de migraciones SQL versionadas |
| `scripts/import_to_d1.py` | Importador SQLite → D1 (probado en copia local) |
| `scripts/verify_d1_import.py` | Verificador integridad SQLite vs D1 |

## Archivos desactivados

| Archivo | Acción | Motivo |
|---------|--------|--------|
| `functions/api/[[path]].js` | Renombrado a `.disabled` | Proxy legacy a backend externo, incompatible con Python Workers |
| `poetry.lock` | Eliminar | Interfiere con resolución de `uv` |

## Dependencias eliminadas

| Dependencia | Motivo |
|-------------|--------|
| `bcrypt` | Extensión C nativa, incompatible con Pyodide |
| `passlib` | Depende de bcrypt |
| `aiosqlite` | Extensión C, D1 usa binding nativo |
| `asyncpg` | Extensión C, PostgreSQL no usado |
| `uvicorn` | Servidor ASGI nativo, Workers provee runtime |
| `slowapi` | Rate limiting local, incompatibles con Workers |
| `httpx` (runtime) | Puede fallar en Workers, sustituido por `pyfetch` |
| `greenlet` | Requerido por SQLAlchemy sync, usar solo async |
| `alembic` | No funciona contra binding D1 |

## Dependencias agregadas

| Dependencia | Versión | Motivo |
|-------------|---------|--------|
| `workers-py` | `>=1.95` | SDK oficial Cloudflare, provee `workers.asgi` |
| `workers-runtime-sdk` | `>=1.95` | Tipos y runtime helpers para Workers |

## Dependencias actualizadas

| Dependencia | Antes | Después | Motivo |
|-------------|-------|---------|--------|
| `fastapi` | 0.168.1 | 0.115.0 | Versión verificada en Pyodide |
| `starlette` | 0.38.6 | 0.37.2 | Compatible con FastAPI 0.115 |
| `pydantic` | 2.14.4 | 2.10.6 | Core puro Python |
| `sqlalchemy` | 2.0.32 | 2.0.25 | Versión verificada en Pyodide |

## Funcionalidades temporalmente deshabilitadas

| Funcionalidad | Motivo |
|---------------|--------|
| `functions/api/[[path]].js` proxy | Proxy legacy a Railway, incompatible con Python Workers |
| Ollama local | No disponible en Cloudflare Workers; usar Workers AI binding |

## Comandos definitivos de Cloudflare

### Build local:
```bash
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

### Pipeline GitHub Actions:
1. `npm ci` + `VITE_API_BASE_URL=/api/v1 npm run build`
2. `curl -LsSf https://astral.sh/uv/install.sh | sh`
3. `uv pip install pywrangler`
4. `uv run pywrangler build --config wrangler.toml`
5. `uv run pywrangler deploy --config wrangler.toml`