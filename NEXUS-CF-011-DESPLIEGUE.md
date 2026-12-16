# NEXUS-CF-011-DESPLIEGUE

> Pipeline de despliegue unificado: Frontend (React/Vite) + Backend (FastAPI/Python Workers) en un solo Worker.

---

## 1. Arquitectura de Despliegue

```
┌─────────────────────────────────────────────────────────┐
│ Cloudflare Worker: nexuscommerceia                      │
│  URL: https://nexusecommerceia.ramrmac.workers.dev      │
├─────────────────────────────────────────────────────────┤
│  run_worker_first = true                                │
│                                                         │
│  ┌──────────────────┐    ┌──────────────────────────┐  │
│  │ Python Worker    │    │ Static Assets            │  │
│  │ (FastAPI ASGI)   │    │ (React build → dist/)    │  │
│  │                  │    │                          │  │
│  │ /api/v1/*        │    │ /, /login, /dashboard,   │  │
│  │                  │    │ /products, /campaigns... │  │
│  │ workers_entry.py │    │ binding: ASSETS          │  │
│  │ Default =        │    │ not_found_handling:      │  │
│  │   asgi.entrypoint│    │   single-page-application│  │
│  └────────┬─────────┘    └──────────────────────────┘  │
│           │                                            │
│           ▼                                            │
│  ┌──────────────────┐                                  │
│  │ D1 Binding: DB   │                                  │
│  │ KV Binding:      │                                  │
│  │   RATE_LIMIT_KV  │                                  │
│  │ AI Binding: AI   │                                  │
│  └──────────────────┘                                  │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Pipeline GitHub Actions (Corregido)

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
        # Output: dist/

      # 3. Python Workers Build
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
        # Output: .pywrangler/ (worker.js + python packages + assets)

      # 4. Tests
      - name: Run Tests
        run: |
          uv pip install pytest pytest-asyncio httpx
          python -m pytest backend/tests/ -v --tb=short

      # 5. Deploy
      - name: Deploy to Cloudflare Workers
        uses: cloudflare/wrangler-action@v3
        with:
          apiToken: ${{ secrets.CF_API_TOKEN }}
          accountId: ${{ secrets.CF_ACCOUNT_ID }}
          environment: production
        env:
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
          PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
          PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
          PEY_WEBHOOK_PUBLIC_URL: https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey
```

---

## 3. Comandos Exactos que Ejecuta Cloudflare

### Build Phase (en GitHub Actions runner):
```bash
# Frontend
npm ci
VITE_API_BASE_URL=/api/v1 npm run build
# → dist/

# Python Worker
uv pip install pywrangler
pywrangler build --config wrangler.toml
# → .pywrangler/worker.js + .pywrangler/python/ + assets copiados
```

### Deploy Phase (wrangler-action):
```bash
# wrangler-action sube el bundle .pywrangler/ a Cloudflare
# Equivalente local:
wrangler deploy --config wrangler.toml --env production
```

---

## 4. Requisitos de Build Reproducible

### uv (resolución determinista)
```bash
# uv.lock se genera/commitea para builds reproducibles
uv lock --project pyproject.toml
git add uv.lock
```

### pywrangler config
`pywrangler` lee `wrangler.toml` y `pyproject.toml`:
- `main = "workers_entry.py"` → entrypoint
- `compatibility_flags = ["python_workers"]` → runtime Python
- `[tool.pywrangler]` → entry-point, compatibility-flags
- `dependencies` en `pyproject.toml` → paquetes a empaquetar

---

## 5. Incorporar uv + pywrangler al Pipeline (Si No Disponibles)

**Opción A: GitHub Actions (recomendado)**
```yaml
- name: Install uv
  run: |
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "$HOME/.cargo/bin" >> $GITHUB_PATH
```
uv se instala en ~30s, cacheable.

**Opción B: Dockerfile para build local**
```dockerfile
# Dockerfile.worker-build
FROM python:3.11-slim
RUN pip install uv
RUN uv pip install pywrangler
WORKDIR /app
COPY . .
RUN pywrangler build --config wrangler.toml
```

**Opción C: Script de bootstrap**
```bash
# scripts/bootstrap_worker.sh
#!/bin/bash
set -e
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.cargo/bin:$PATH"
uv pip install pywrangler
pywrangler build --config wrangler.toml
```

---

## 6. Variables de Entorno y Secrets en Despliegue

### En GitHub Actions (secrets):
| Secret | Uso |
|--------|-----|
| `CF_API_TOKEN` | Token API Cloudflare (wrangler-action) |
| `CF_ACCOUNT_ID` | Account ID Cloudflare |
| `SECRET_KEY` | JWT secret (≥32 chars) |
| `PEY_API_KEY` | API Key Pey producción |
| `PEY_API_SECRET` | API Secret Pey producción |
| `PEY_WEBHOOK_SECRET` | Webhook secret Pey |
| `PEY_WEBHOOK_PUBLIC_URL` | URL pública webhook |

### En Cloudflare Dashboard (Worker Settings > Variables):
| Variable | Tipo | Valor |
|----------|------|-------|
| `ENVIRONMENT` | Plain | `production` |
| `DEBUG` | Plain | `false` |
| `API_V1_PREFIX` | Plain | `/api/v1` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Plain | `30` |
| `PEY_SANDBOX` | Plain | `false` |
| `PEY_BASE_URL` | Plain | `https://api.pey.mx` |
| `OLLAMA_DEFAULT_MODEL` | Plain | `@cf/meta/llama-3-8b-instruct` |
| `SECRET_KEY` | **Secret** | (desde GitHub secret) |
| `PEY_API_KEY` | **Secret** | (desde GitHub secret) |
| `PEY_API_SECRET` | **Secret** | (desde GitHub secret) |
| `PEY_WEBHOOK_SECRET` | **Secret** | (desde GitHub secret) |

**NO** poner secretos en `[vars]` de wrangler.toml.

---

## 7. Verificación Post-Deploy

```bash
# 1. Health checks
curl https://nexusecommerceia.ramrmac.workers.dev/health
curl https://nexusecommerceia.ramrmac.workers.dev/health/db

# 2. Frontend
curl -I https://nexusecommerceia.ramrmac.workers.dev/
curl -I https://nexusecommerceia.ramrmac.workers.dev/assets/index-*.js

# 3. SPA routes
curl -s -o /dev/null -w "%{http_code}" https://nexusecommerceia.ramrmac.workers.dev/dashboard

# 4. API
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test@nexus.local","password":"TestPass123!"}'

# 5. Logs
wrangler tail nexuscommerceia --format=pretty
```

---

## 8. Rollback

```bash
# Listar deployments
wrangler deployments list nexuscommerceia

# Rollback a versión anterior
wrangler rollback nexuscommerceia <deployment-id>
```

---

## 9. Checklist Pre-Deploy Final

- [ ] `requirements.txt` / `pyproject.toml` con versiones compatibles (ver DEPENDENCIAS.md)
- [ ] `wrangler.toml` corregido (sin `[python]`, con `run_worker_first`, IDs reales)
- [ ] `database_id` real de D1 en wrangler.toml
- [ ] KV namespace IDs reales (si se usa rate limit)
- [ ] Secrets configurados en Cloudflare Dashboard
- [ ] `pywrangler build` exitoso localmente
- [ ] Tests pasan (`pytest backend/tests/`)
- [ ] Frontend build genera `dist/`
- [ ] `VITE_API_BASE_URL=/api/v1` en build de producción
- [ ] Pruebas obligatorias de `NEXUS-CF-011-PRUEBAS.md` aprobadas
- [ ] Aprobación explícita para deploy a producción

---

## 10. No Activar / No Configurar

- ❌ Facturación Cloudflare (plan gratuito suficiente para pilot)
- ❌ Workers Paid / KV Paid / D1 Paid
- ❌ Dominio personalizado (mantener `*.workers.dev`)
- ❌ Segundo Worker o servicio externo
- ❌ Docker en runtime de producción
- ❌ Pagos reales Pey sin autorización escrita