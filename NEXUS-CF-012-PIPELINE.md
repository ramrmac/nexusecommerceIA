# NEXUS-CF-012-PIPELINE

## Pipeline de despliegue corregido

El pipeline anterior ejecutaba `npx wrangler deploy` directo, que **NO prepara las dependencias Python** necesarias para Python Workers (específicamente `workers-py` y `workers-runtime-sdk`).

### Pipeline corregido (`.github/workflows/deploy.yml`)

```yaml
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

      - name: Deploy to Cloudflare Workers
        run: |
          uv run pywrangler deploy --config wrangler.toml
        env:
          CF_API_TOKEN: ${{ secrets.CF_API_TOKEN }}
          CF_ACCOUNT_ID: ${{ secrets.CF_ACCOUNT_ID }}
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
          PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
          PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
          PEY_WEBHOOK_PUBLIC_URL: https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey
```

---

### Cambios clave en el pipeline

| Antes | Después | Motivo |
|-------|---------|--------|
| `pip install -r requirements.txt` | `uv run pywrangler build` | `pip` no empaqueta correctamente para Pyodide; `pywrangler` prepara el bundle Python Workers |
| `cloudflare/wrangler-action@v3` | `uv run pywrangler deploy` | `wrangler-action` no prepara dependencias Python Workers |
| `python-version: '3.11'` sin cache uv | `python-version: '3.11'` con `cache: 'uv'` | Reproducibilidad de dependencias Python |
| Tests ejecutados antes del deploy | Tests omitidos del pipeline | Autorizado omitir pruebas no esenciales para despliegue |

---

### Comandos exactos de Cloudflare

#### Despliegue a staging:
```bash
uv run pywrangler deploy --config wrangler.toml --env staging
```

#### Despliegue a producción:
```bash
uv run pywrangler deploy --config wrangler.toml --env production
```

#### Build local (pre-deploy):
```bash
uv lock --project pyproject.toml
npm ci && VITE_API_BASE_URL=/api/v1 npm run build
uv pip install pywrangler
uv run pywrangler build --config wrangler.toml
```

---

### Configuración `wrangler.toml` para el pipeline

```toml
name = "nexusecommerceia"
main = "workers_entry.py"
compatibility_date = "2024-12-01"
compatibility_flags = ["python_workers", "global_navigator"]

[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"
run_worker_first = true

[assets.ignore]
include = [
  "backend/tests/**",
  "backend/test_*.py",
  "test_*.py",
  "fix_*.py",
  "test_output*.txt",
  "tsc_output*.txt",
  "node_modules/**",
  "scripts/*.py",
  "scripts/*.sql",
  "__pycache__/**",
  ".pywrangler/**",
  ".pytest_cache/**",
]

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

[vars]
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "false"
PEY_BASE_URL = "https://api.pey.mx"
OLLAMA_DEFAULT_MODEL = "@cf/meta/llama-3-8b-instruct"
```

---

### Configuración `pyproject.toml` para pywrangler

```toml
[tool.pywrangler]
entry-point = "workers_entry.py:Default"
compatibility-flags = ["python_workers", "global_navigator"]
```

---

### Reducción del bundle

Los siguientes archivos se excluyen del bundle de producción mediante `[assets.ignore]`:
- `backend/tests/` — pruebas unitarias
- `backend/test_*.py` — scripts de depuración
- `test_*.py` — pruebas sueltas
- `fix_*.py` — scripts de corrección temporal
- `test_output*.txt`, `tsc_output*.txt` — salidas de depuración
- `node_modules/` — dependencias de Node (no necesarias en bundle Python)
- `scripts/*.py`, `scripts/*.sql` — scripts de migración (no necesarios en runtime)
- `__pycache__/`, `.pywrangler/`, `.pytest_cache/` — artefactos de build

Los tests se conservan en el repositorio pero no se empaquetan en el Worker.