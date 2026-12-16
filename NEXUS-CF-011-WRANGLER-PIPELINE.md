# NEXUS-CF-011-WRANGLER-PIPELINE

## 1. Pipeline actual (problemático)

```yaml
# .github/workflows/deploy.yml (actual)
- name: Install Python deps
  run: |
    pip install --upgrade pip
    pip install -r requirements.txt

- name: Deploy to Cloudflare Workers
  uses: cloudflare/wrangler-action@v3
  with:
    apiToken: ${{ secrets.CF_API_TOKEN }}
    accountId: ${{ secrets.CF_ACCOUNT_ID }}
    environment: production
```

**Problemas:**
1. `pip install -r requirements.txt` no instala `workers-py` (SDK oficial)
2. No usa `pywrangler` para empaquetar dependencias Python
3. Wrangler recibe código sin el SDK de runtime Python Workers
4. El paquete `workers` de PyPI (homónimo) se instala en su lugar

## 2. Pipeline oficial recomendado por Cloudflare

### Herramientas requeridas

| Herramienta | Versión | Propósito |
|-------------|---------|-----------|
| `uv` | Latest | Resolución de dependencias rápida y reproducible |
| `pywrangler` | `>=1.95` | Build y deploy de Python Workers (wrapper de Wrangler) |

### Flujo oficial

```bash
# 1. Instalar uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Instalar pywrangler
uv pip install pywrangler

# 3. Desarrollo local
uv run pywrangler dev

# 4. Build para producción
uv run pywrangler build --config wrangler.toml

# 5. Deploy
uv run pywrangler deploy --config wrangler.toml
```

### Qué hace `pywrangler build`

1. Lee `pyproject.toml` y resuelve dependencias con `uv` (genera `uv.lock`)
2. Instala dependencias en entorno virtual aislado compatible con Pyodide
3. Empaqueta código Python + dependencias en formato Workers
4. Copia assets estáticos (`dist/`) al bundle
5. Genera `worker.js` entrypoint que carga el runtime Python

## 3. GitHub Actions CORREGIDO

```yaml
# .github/workflows/deploy.yml (CORREGIDO)
name: Deploy Nexus to Cloudflare Workers

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  deployments: write

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      # 1. Checkout
      - uses: actions/checkout@v4

      # 2. Frontend Build
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - name: Build Frontend
        run: |
          npm ci
          VITE_API_BASE_URL=/api/v1 npm run build
        # Genera dist/

      # 3. Python Workers Build con uv + pywrangler
      - name: Install uv
        run: |
          curl -LsSf https://astral.sh/uv/install.sh | sh
          echo "$HOME/.cargo/bin" >> $GITHUB_PATH

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'uv'

      - name: Install pywrangler
        run: |
          uv pip install pywrangler

      - name: Build Python Worker
        run: |
          uv run pywrangler build --config wrangler.toml
        # Genera bundle en .pywrangler/

      # 4. Tests (opcional, con dependencias de dev)
      - name: Run Tests
        run: |
          uv sync --group dev
          uv run pytest backend/tests/ -v --tb=short

      # 5. Deploy con pywrangler (no wrangler-action)
      - name: Deploy to Cloudflare Workers
        run: |
          uv run pywrangler deploy --config wrangler.toml
        env:
          CF_API_TOKEN: ${{ secrets.CF_API_TOKEN }}
          CF_ACCOUNT_ID: ${{ secrets.CF_ACCOUNT_ID }}
          # Secrets para el Worker (se inyectan en runtime)
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
          PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
          PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
          PEY_WEBHOOK_PUBLIC_URL: https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey
```

**Cambios clave:**
- ❌ `pip install -r requirements.txt` → ✅ `uv run pywrangler build`
- ❌ `cloudflare/wrangler-action@v3` → ✅ `uv run pywrangler deploy`
- ✅ `uv` cache en GitHub Actions para builds rápidos
- ✅ `pywrangler` maneja dependencias Python Workers correctamente

## 4. Configuración wrangler.toml validada

```toml
name = "nexusecommerceia"
main = "workers_entry.py"
compatibility_date = "2024-12-01"
compatibility_flags = ["python_workers", "global_navigator"]

# Frontend Assets (Workers Static Assets)
[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"
run_worker_first = true

# Bindings
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "6d1bbcdd-ec6a-439b-863a-dec229180aac"

[[kv_namespaces]]
binding = "RATE_LIMIT_KV"
id = "10e2c13940624328ac83b586b2fec6cc"
preview_id = "10e2c13940624328ac83b586b2fec6cc"

[ai]
binding = "AI"

# Variables de entorno (no secretos)
[vars]
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "false"
PEY_BASE_URL = "https://api.pey.mx"
OLLAMA_DEFAULT_MODEL = "@cf/meta/llama-3-8b-instruct"
```

**Validaciones:**
- ✅ `main = "workers_entry.py"` — Entry point ASGI correcto
- ✅ `compatibility_flags = ["python_workers"]` — Habilita runtime Python
- ✅ `[assets]` con `run_worker_first = true` — API antes que SPA
- ✅ Bindings D1, KV, AI con IDs reales
- ✅ Sin campo `[python]` inválido (eliminado)

## 5. pyproject.toml para pywrangler

```toml
[project]
name = "nexuscommerceia"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "workers-py>=1.95",
    "workers-runtime-sdk>=1.95",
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
```

**Claves para pywrangler:**
- `[tool.pywrangler]` con `entry-point` y `compatibility-flags`
- `workers-py` y `workers-runtime-sdk` en `dependencies` (runtime)
- `dev` dependency-group para tests

## 6. Comandos de validación local

```bash
# 1. Instalar herramientas
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env
uv pip install pywrangler

# 2. Build local
uv run pywrangler build --config wrangler.toml

# 3. Verificar bundle generado
ls -la .pywrangler/
# Debe contener: worker.js, python/, assets/

# 4. Test importación entrypoint
uv run python -c "
import sys
sys.path.insert(0, 'backend')
from workers_entry import Default
print('✅ Entrypoint OK:', type(Default))
"

# 5. Test app FastAPI
uv run python -c "
import sys
sys.path.insert(0, 'backend')
from backend.app.main import create_app
app = create_app()
print('✅ FastAPI OK:', app.title)
print('Routes:', len(app.routes))
"

# 6. Dev server local (requiere login Cloudflare)
uv run pywrangler dev --config wrangler.toml

# 7. Deploy manual
uv run pywrangler deploy --config wrangler.toml
```

## 7. Variables de entorno y Secrets

### En GitHub Actions (secrets)
```yaml
env:
  CF_API_TOKEN: ${{ secrets.CF_API_TOKEN }}
  CF_ACCOUNT_ID: ${{ secrets.CF_ACCOUNT_ID }}
  SECRET_KEY: ${{ secrets.SECRET_KEY }}
  PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
  PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
  PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
  PEY_WEBHOOK_PUBLIC_URL: https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey
```

### En Cloudflare Dashboard (Worker Settings > Variables)
| Variable | Tipo | Valor |
|----------|------|-------|
| `ENVIRONMENT` | Plain | `production` |
| `DEBUG` | Plain | `false` |
| `API_V1_PREFIX` | Plain | `/api/v1` |
| `SECRET_KEY` | **Secret** | (desde GitHub secret) |
| `PEY_API_KEY` | **Secret** | (desde GitHub secret) |
| `PEY_API_SECRET` | **Secret** | (desde GitHub secret) |
| `PEY_WEBHOOK_SECRET` | **Secret** | (desde GitHub secret) |

**NO** poner secretos en `[vars]` de wrangler.toml ni en código.

## 7. Checklist de validación pipeline

| Paso | Comando | Validación |
|------|---------|------------|
| 1. uv instalado | `uv --version` | ✅ |
| 2. pywrangler instalado | `uv run pywrangler --version` | `>=1.95` |
| 3. Build exitoso | `uv run pywrangler build --config wrangler.toml` | ✅ Sin errores |
| 4. Bundle generado | `ls .pywrangler/worker.js` | Existe |
| 5. Entrypoint importa | `uv run python -c "from workers_entry import Default"` | ✅ |
| 6. App FastAPI | `uv run python -c "from backend.app.main import create_app; create_app()"` | ✅ |
| 7. Deploy dry-run | `uv run pywrangler deploy --dry-run --config wrangler.toml` | ✅ |
| 8. Deploy real | `uv run pywrangler deploy --config wrangler.toml` | ✅ |

---

**Resultado:** Pipeline corregido para usar `uv` + `pywrangler` como recomienda Cloudflare oficialmente. Elimina `pip install -r requirements.txt` y `wrangler-action` en favor del toolchain oficial Python Workers.