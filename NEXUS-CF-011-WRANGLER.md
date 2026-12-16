# NEXUS-CF-011-WRANGLER

> Configuración corregida de Wrangler para Cloudflare Python Workers.

---

## 1. Problemas en wrangler.toml Actual

| Problema | Descripción |
|----------|-------------|
| Campo `[python]` inválido | Top-level field no reconocido; causa warning "Unexpected fields found in top-level field: python" |
| Build command incorrecto | `pip install -r requirements.txt && python -m compileall backend` no es el empaquetado de Python Workers |
| `database_id = "xxx"` | Placeholder; debe ser el ID real de la D1 creada por el usuario |
| KV `id = "xxx"` | Placeholder |
| Falta `run_worker_first = true` | Necesario para que Worker maneje `/api/*` antes que assets SPA |
| `compatibility_date` antigua | `2024-12-01` → actualizar a fecha reciente |

---

## 2. wrangler.toml CORREGIDO

```toml
name = "nexuscommerceia"
main = "workers_entry.py"
compatibility_date = "2024-12-01"
compatibility_flags = ["python_workers", "global_navigator"]

# IMPORTANTE: Worker primero para interceptar /api/* antes que assets
run_worker_first = true

# Frontend Assets (Workers Static Assets)
[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"

# Bindings
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "<DATABASE_ID_REAL>"  # Reemplazar con ID real de la D1 creada

[[kv_namespaces]]
binding = "RATE_LIMIT_KV"
id = "<KV_ID_REAL>"        # Reemplazar con ID real del namespace KV
preview_id = "<KV_PREVIEW_ID_REAL>"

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

# NO incluir campo [python] - inválido
# Las dependencias Python se resuelven via pyproject.toml + uv/pywrangler
```

---

## 3. Qué Pretendía Configurar el Campo `[python]` Inválido

El campo original:
```toml
[python]
version = "3.11"
requirements = "requirements.txt"
```

**Intención**: Especificar versión de Python y archivo de dependencias para el runtime.

**Por qué es inválido**: Wrangler no usa `[python]` en top-level. La versión de Python se define en `compatibility_flags` y `compatibility_date`. Las dependencias se resuelven via `pyproject.toml` + `uv` + `pywrangler` en el pipeline de build.

**Solución**: Eliminar el campo. Configurar dependencias en `pyproject.toml` (ver `NEXUS-CF-011-DEPENDENCIAS.md`).

---

## 4. Obtención de IDs Reales (Pendiente del Usuario)

El usuario ya creó la D1. Necesita proporcionar:

```bash
# Obtener database_id de la D1 creada
wrangler d1 list

# Ejemplo salida:
# ┌──────────────┬──────────────────────────────────────┬─────────┐
# │ name         │ id                                   │ size    │
# ├──────────────┼──────────────────────────────────────┼─────────┤
# │ nexus-db     │ a1b2c3d4-e5f6-7890-abcd-ef1234567890 │ 123 KB  │
# └──────────────┴──────────────────────────────────────┴─────────┘
```

Y para KV (si se usa rate limiting):
```bash
wrangler kv namespace list
```

**Actualizar wrangler.toml** con los IDs reales antes de deploy.

---

## 5. GitHub Actions - Pipeline Corregido

Archivo: `.github/workflows/deploy.yml`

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
      - uses: actions/checkout@v4

      # Frontend
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - name: Build Frontend
        run: |
          npm ci
          VITE_API_BASE_URL=/api/v1 npm run build

      # Python Workers - usar uv + pywrangler
      - name: Install uv
        run: |
          curl -LsSf https://astral.sh/uv/install.sh | sh
          echo "$HOME/.cargo/bin" >> $GITHUB_PATH

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install pywrangler
        run: |
          uv pip install pywrangler

      - name: Build Python Worker
        run: |
          pywrangler build --config wrangler.toml

      - name: Run Tests
        run: |
          uv pip install pytest pytest-asyncio httpx
          python -m pytest backend/tests/ -v --tb=short

      - name: Deploy to Cloudflare Workers
        uses: cloudflare/wrangler-action@v3
        with:
          apiToken: ${{ secrets.CF_API_TOKEN }}
          accountId: ${{ secrets.CF_ACCOUNT_ID }}
          environment: production
          # wrangler.toml ya tiene la config; no pasar --env
        env:
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
          PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
          PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
          PEY_WEBHOOK_PUBLIC_URL: https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey
```

**Cambios clave**:
1. `uv` + `pywrangler` para build reproducible
2. `pywrangler build` empaqueta dependencias Python correctamente para Pyodide
3. Eliminado `pip install -r requirements.txt` directo
4. Tests corren con dependencias de test instaladas via `uv`

---

## 6. Secrets en Cloudflare Dashboard

Configurar en **Workers & Pages > nexuscommerceia > Settings > Variables**:

| Nombre | Tipo | Valor |
|--------|------|-------|
| `SECRET_KEY` | Secret | Clave JWT ≥32 chars (generar: `openssl rand -base64 32`) |
| `PEY_API_KEY` | Secret | Clave API Pey producción |
| `PEY_API_SECRET` | Secret | Secret API Pey producción |
| `PEY_WEBHOOK_SECRET` | Secret | Secret webhook Pey |

**NO** poner en `[vars]` ni en código. El binding se inyecta en `workers_entry.py` como variable global.

---

## 7. Verificación de Configuración

```bash
# Validar wrangler.toml
wrangler deploy --dry-run

# Verificar bindings
wrangler secret list
wrangler d1 list
wrangler kv namespace list
```

---

## 8. Checklist de Despliegue Wrangler

- [ ] `database_id` real en `[[d1_databases]]`
- [ ] `id` y `preview_id` reales en `[[kv_namespaces]]` (si se usa rate limit KV)
- [ ] Campo `[python]` eliminado
- [ ] `run_worker_first = true` presente
- [ ] `compatibility_flags = ["python_workers", "global_navigator"]`
- [ ] `main = "workers_entry.py"` apunta al entrypoint correcto
- [ ] `[assets]` apunta a `dist/` con `binding = "ASSETS"`
- [ ] Secrets configurados en Dashboard (no en wrangler.toml)
- [ ] GitHub Actions usa `uv` + `pywrangler build`