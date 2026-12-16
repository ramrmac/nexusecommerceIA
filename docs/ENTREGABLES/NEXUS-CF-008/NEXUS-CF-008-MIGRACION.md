# NEXUS-CF-008 — Plan de Migración a Cloudflare Workers

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** 4 — Plan de Migración Detallado

---

## 1. Estrategia General: Etapas Incrementales

Siguiendo la estrategia definida en el brief:

| Etapa | Objetivo | Entregable | Validación |
|-------|----------|------------|------------|
| **A** | Auditoría sin modificaciones | `AUDITORIA.md`, `COMPATIBILIDAD.md` | ✅ Completado |
| **B** | Prototipo aislado | Worker funcional con FastAPI + D1 + Assets | Health check + demo login |
| **C** | Persistencia | D1 migración + datos demo | CRUD completo |
| **D** | Migración funcional | Módulos adaptados + regresiones | Tests passing |
| **E** | Integración | Worker unificado + deploy | E2E público |
| **F** | Validación | Pruebas públicas completas | `VALIDACION_PUBLICA_COMPLETA` |
| **G** | Retirada controlada | Legacy offline + rollback plan | Sin dependencias legacy |

---

## 2. Etapa A — Auditoría (COMPLETADA)

**Estado:** ✅ `AUDITORIA_COMPLETADA`

Entregables generados:
- `NEXUS-CF-008-AUDITORIA.md` — Inventario completo
- `NEXUS-CF-008-COMPATIBILIDAD.md` — Matriz de dependencias
- `NEXUS-CF-008-ARQUITECTURA.md` — Arquitectura objetivo

---

## 3. Etapa B — Prototipo Aislado (Semana 1-2)

### 3.1 Objetivo
Worker funcional con:
- FastAPI montado via ASGI adapter
- D1 database binding
- Static Assets sirviendo frontend React
- Health check + Auth demo funcionando

### 3.2 Tareas

| ID | Tarea | Detalle | Archivos Nuevos |
|----|-------|---------|-----------------|
| B1 | `wrangler.toml` | Config principal con bindings D1, KV, AI, Assets | `wrangler.toml` |
| B2 | `workers_entry.py` | Entrada ASGI + bindings injection | `workers_entry.py` |
| B3 | `requirements.txt` | Dependencias compatibles (sin uvicorn, aiosqlite, bcrypt, etc.) | `requirements.txt` |
| B4 | `backend/app/main.py` | Lifespan con bindings, CORS, health checks | Modificado |
| B5 | `backend/app/core/config.py` | Settings sin defaults inseguros, bindings opcionales | Modificado |
| B6 | `backend/app/core/database_d1.py` | Driver D1 + SQLAlchemy adapter | Nuevo |
| B7 | `backend/app/core/crypto.py` | Web Crypto JWT + PBKDF2 hash | Nuevo |
| B8 | `backend/app/core/http_client.py` | pyfetch wrapper | Nuevo |
| B9 | `vite.config.ts` | `base: '/'` | Modificado |
| B10 | Deploy test | `wrangler deploy` en staging | - |

### 3.3 Criterios de Validación Etapa B

```bash
# 1. Health check
curl https://nexus-staging.workers.dev/health
# → 200 OK {"status": "healthy"}

# 2. Health check DB
curl https://nexus-staging.workers.dev/health/db
# → 200 OK {"status": "healthy", "database": "connected"}

# 3. Auth demo via Worker
curl -X POST https://nexus-staging.workers.dev/api/v1/auth/demo
# → 200 OK + JWT válido

# 4. Frontend carga
curl https://nexus-staging.workers.dev/
# → 200 OK + HTML React

# 5. Assets cargan
curl https://nexus-staging.workers.dev/assets/index-*.js
# → 200 OK + JS
```

---

## 4. Etapa C — Persistencia D1 (Semana 2-3)

### 4.1 Migración Esquema SQLite → D1

```sql
-- scripts/d1_schema.sql
-- Adaptado de Alembic + modelos SQLAlchemy
-- D1 usa SQLite dialect con limitaciones:
-- - Sin ALTER TABLE complex
-- - Sin FOREIGN KEY enforcement por defecto
-- - JSON functions nativas (json_extract, json_set)

CREATE TABLE users (
    id BLOB PRIMARY KEY,  -- UUID as 16 bytes
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    avatar_url TEXT,
    role TEXT DEFAULT 'operator',
    status TEXT DEFAULT 'active',
    permissions TEXT DEFAULT '[]',  -- JSON
    last_login TEXT,
    email_verified INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT,
    is_deleted INTEGER DEFAULT 0
);

CREATE TABLE workspaces (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    description TEXT,
    logo_url TEXT,
    settings TEXT DEFAULT '{}',
    is_active INTEGER DEFAULT 1,
    owner_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id)
);

-- ... resto de tablas
```

### 4.2 Script Migración Datos

```python
# scripts/migrate_sqlite_to_d1.py
import sqlite3
from cloudflare import D1Database

async def migrate_table(cursor, d1: D1Database, table: str, pk: str):
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    if not rows:
        return
    
    columns = [desc[0] for desc in cursor.description]
    placeholders = ", ".join(["?" for _ in columns])
    cols_str = ", ".join(columns)
    
    batch_size = 100
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i+batch_size]
        for row in batch:
            await d1.prepare(
                f"INSERT OR REPLACE INTO {table} ({cols_str}) VALUES ({placeholders})"
            ).bind(*row).run()

# Ejecutar: python scripts/migrate_sqlite_to_d1.py
```

### 4.3 Validación Etapa C

| Prueba | Comando | Esperado |
|--------|---------|----------|
| CRUD Usuario | POST/GET `/api/v1/auth/register` + `/me` | 201/200 |
| Persistencia | Reiniciar Worker → GET `/me` | Datos conservados |
| Workspace isolation | Usuario A no ve datos Usuario B | 403/empty |
| Transacciones | POST/GET `/api/v1/payments/cobros` | 201/200 |

---

## 5. Etapa D — Migración Funcional (Semana 3-5)

### 5.1 Módulos por Prioridad

| Prioridad | Módulo | Endpoints Clave | Dependencias Adaptadas |
|-----------|--------|-----------------|------------------------|
| 1 | **Auth** | `/auth/login`, `/register`, `/demo`, `/me` | crypto.py, database_d1.py |
| 2 | **Dashboard** | `/dashboard/summary` | database_d1.py |
| 3 | **Payments** | `/payments/cobros`, `/transactions` | database_d1.py, http_client.py (PEY) |
| 4 | **Products** | `/products`, `/market/niches` | database_d1.py |
| 5 | **Sales/Leads** | `/sales/leads`, `/campaigns` | database_d1.py |
| 6 | **Workflows** | `/workflows`, `/execute` | database_d1.py, ai_provider.py |
| 7 | **Analytics** | `/analytics/overview`, `/funnel` | database_d1.py |
| 8 | **Agents** | `/agents`, `/collaboration` | database_d1.py |
| 9 | **Conversations** | `/conversations`, `/chatbots` | database_d1.py |
| 10 | **Ollama → Workers AI** | `/ollama/generate` | ai_provider.py (Workers AI) |

### 5.2 Adaptaciones por Módulo

#### Auth (backend/app/api/v1/endpoints/auth.py)
```python
# Cambios requeridos:
# 1. Importar crypto.py en lugar de python-jose + bcrypt
from app.core.crypto import jwt_handler, hash_handler

# 2. login/register usan hash_handler.verify_password / hash_handler.hash_password
# 3. JWT usa jwt_handler.create_token / verify_token
# 4. require_not_demo() sin cambios
```

#### Payments (backend/app/api/v1/endpoints/payments.py)
```python
# Cambios requeridos:
# 1. http_client.py para llamadas PEY
from app.core.http_client import fetch_client

# 2. Webhook endpoint público para PEY callbacks
@router.post("/webhooks/pey")
async def pey_webhook(request: Request):
    # Verificar signature con crypto
    pass
```

#### Ollama → Workers AI (backend/app/services/ai_provider.py)
```python
# Nuevo servicio
class AIProvider:
    def __init__(self, ai_binding):
        self.ai = ai_binding
    
    async def generate(self, prompt: str, model: str = "@cf/meta/llama-3-8b-instruct"):
        if not self.ai:
            return {"status": "error", "error": "AI not available"}
        response = await self.ai.run(model, {"prompt": prompt})
        return {"status": "ok", "response": response.response}
```

### 5.3 Testing Regresión por Módulo

```bash
# Script de testing automatizado
#!/bin/bash
BASE="https://nexus-staging.workers.dev"

echo "=== Auth ==="
curl -X POST $BASE/api/v1/auth/demo | jq .
curl -X POST $BASE/api/v1/auth/register -d '{"email":"test@test.com","password":"pass123","full_name":"Test"}' | jq .
curl -X POST $BASE/api/v1/auth/login -d "username=test@test.com&password=pass123" | jq .

echo "=== Dashboard ==="
TOKEN=$(curl -s -X POST $BASE/api/v1/auth/demo | jq -r .access_token)
curl -H "Authorization: Bearer $TOKEN" $BASE/api/v1/dashboard/summary?range=7d | jq .

echo "=== Payments ==="
curl -H "Authorization: Bearer $TOKEN" $BASE/api/v1/payments/transactions | jq .

echo "=== Products ==="
curl -H "Authorization: Bearer $TOKEN" $BASE/api/v1/products | jq .

echo "=== Workflows ==="
curl -H "Authorization: Bearer $TOKEN" $BASE/api/v1/workflows | jq .
```

---

## 6. Etapa E — Integración y Deploy (Semana 5-6)

### 6.1 Workers Builds Configuración

```yaml
# .github/workflows/deploy.yml
name: Deploy Nexus to Cloudflare Workers

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
      
      - name: Build Frontend
        run: |
          npm ci
          VITE_API_BASE_URL=/api/v1 npm run build
      
      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install Python deps
        run: |
          pip install --upgrade pip
          pip install -r requirements.txt
      
      - name: Run Tests
        run: |
          python -m pytest backend/tests/ -v
      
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

### 6.2 Secrets Requeridos (Cloudflare Dashboard)

| Secret | Descripción | Generación |
|--------|-------------|------------|
| `SECRET_KEY` | JWT signing | `openssl rand -base64 32` |
| `PEY_API_KEY` | Credencial PEY | Cuenta PEY |
| `PEY_API_SECRET` | Credencial PEY | Cuenta PEY |
| `PEY_WEBHOOK_SECRET` | Validación webhook | `openssl rand -base64 32` |

### 6.3 Variables de Entorno (wrangler.toml [vars])

```toml
[vars]
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "false"
PEY_BASE_URL = "https://api.pey.mx"
PEY_WEBHOOK_PUBLIC_URL = "https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey"
OLLAMA_DEFAULT_MODEL = "@cf/meta/llama-3-8b-instruct"
```

---

## 7. Etapa F — Validación Pública (Semana 6)

### 7.1 Checklist Validación Completa

| # | Prueba | Comando/URL | Criterio Éxito |
|---|--------|-------------|----------------|
| 1 | Health check | `GET /health` | 200 + JSON healthy |
| 2 | DB Health | `GET /health/db` | 200 + connected |
| 3 | Demo Login | `POST /api/v1/auth/demo` | 200 + JWT |
| 4 | Registro | `POST /api/v1/auth/register` | 201 + user |
| 5 | Login | `POST /api/v1/auth/login` | 200 + JWT |
| 6 | Perfil | `GET /api/v1/auth/me` | 200 + user data |
| 5 | Dashboard | `GET /dashboard` + token | 200 + KPIs |
| 6 | Products | `GET /products` | 200 + list |
| 6 | Payments | `GET /payments/transactions` | 200 + list |
| 7 | Demo Mode | UI badge "MODO DEMO" | Visible |
| 8 | Demo Write Block | POST en demo | 403 error |
| 9 | CORS | OPTIONS /api/v1/auth/demo | Headers correctos |
| 10 | Frontend Load | `GET /` | 200 + React app |
| 11 | SPA Routing | Navegar /dashboard | Sin 404 |
| 12 | Assets | JS/CSS load | 200 OK |
| 12 | PEY Webhook | `POST /api/v1/payments/webhooks/pey` | 200 OK |

### 7.2 Pruebas de Carga Básica

```bash
# 50 requests concurrentes a health
for i in {1..50}; do curl -s -o /dev/null -w "%{http_code}\n" https://nexus.workers.dev/health & done | sort | uniq -c

# 20 logins concurrentes
for i in {1..20}; do curl -s -X POST https://nexus.workers.dev/api/v1/auth/demo & done | jq -r '.access_token | length' | sort | uniq -c
```

---

## 8. Etapa G — Retirada Controlada

### 8.1 Plan Rollback

| Paso | Acción | Tiempo |
|------|--------|--------|
| 1 | Mantener Workers anterior (versionado) | Inmediato |
| 2 | DNS/Route switch back | < 1 min |
| 3 | Verificar frontend legacy | 2 min |
| 4 | Notificar equipo | 5 min |

### 8.2 Limpieza Legacy

| Recurso | Acción | Cuando |
|---------|--------|--------|
| Railway/Fly.io backend | Eliminar proyecto | Tras 1 semana estable |
| SQLite local | Archivar backup | Tras validación |
| Docker Compose | Archivar | Tras validación |
| Cloudflare Worker proxy | Eliminar `functions/api` | Tras migración completa |

---

## 9. Cronograma Resumido

| Semana | Etapa | Hitos Clave |
|--------|-------|-------------|
| 1 | B - Prototipo | Worker + FastAPI + D1 + Assets + Health + Demo auth |
| 2 | C - Persistencia | Esquema D1 + Migración datos + CRUD validado |
| 3 | D1 - Auth + Dashboard | Login, register, demo, dashboard, profile |
| 4 | D2 - Payments + Products | Cobros, transacciones, catálogo |
| 5 | D3 - Resto módulos | Sales, Workflows, Analytics, Agents, Conversations |
| 6 | E+F - Deploy + Validación | CI/CD, deploy producción, validación pública |
| 7 | G - Retirada | Cleanup legacy, rollback plan documentado |

---

## 10. Riesgos y Mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| D1 driver incompleto | Alta | Crítico | Prototipo temprano (Etapa B), fallback a raw SQL |
| Web Crypto JWT bugs | Media | Alto | Tests exhaustivos, fallback local |
| Workers AI quota | Media | Medio | Fallback a proveedor externo / desactivar |
| D1 query limits | Media | Medio | Connection pooling, query optimization |
| Pyodide package incompat | Media | Alto | Revisar cada dep en requirements.txt |
| Cold starts Workers | Baja | Medio | Keep-alive / min instances |

---

## 11. Clasificación

**MIGRACION_PLANIFICADA**

> Plan detallado en 7 etapas, 6-7 semanas estimadas.
> Requiere prototipo temprano (Etapa B) para validar viabilidad técnica antes de comprometer migración completa.
> Bloqueadores identificados con mitigaciones definidas.