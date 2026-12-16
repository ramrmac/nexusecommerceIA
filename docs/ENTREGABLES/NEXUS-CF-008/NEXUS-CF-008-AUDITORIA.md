# NEXUS-CF-008 — Auditoría de Migración a Arquitectura Full-Stack Unificada en Cloudflare

**Proyecto:** Nexus Affiliate Commerce AI  
**Fecha:** 2026-12-17  
**Fase:** 0 — Inventario y Auditoría (sin modificaciones)

---

## 1. Estructura Real del Repositorio

```
I:/PROYECTOS/nexuscommerceIA/
├── .env                          # Variables desarrollo (contiene secrets reales)
├── .env.example                  # Plantilla sin secrets
├── .env.production               # Template producción (VITE_API_BASE_URL=/api/v1)
├── .oxlintrc.json
├── Dockerfile.frontend           # Multi-stage: Node build → Nginx
├── Dockerfile.backend            # Multi-stage: Python 3.11 → FastAPI
├── docker-compose.yml            # Dev: frontend, backend, PostgreSQL, Ollama, Redis, Caddy
├── docker-compose.prod.yml       # Prod: backend, PostgreSQL, Ollama opcional
├── nginx.frontend.conf           # Proxy /api/* → backend:8000
├── Caddyfile                     # Auto-HTTPS local
├── .dockerignore
├── functions/
│   └── api/[[path]].js           # Cloudflare Worker proxy /api/* → backend remoto
├── package.json                  # Frontend: React 19, Vite 8, TS 7, Tailwind 4
├── package-lock.json
├── pyproject.toml                # Backend: FastAPI 0.168, SQLAlchemy 2.1, Poetry
├── poetry.lock
├── tsconfig.json / .app.json / .node.json
├── vite.config.ts                # Proxy dev /api → localhost:8000
├── src/                          # FRONTEND (React + TypeScript + Vite)
│   ├── main.tsx                  # Entry point
│   ├── App.tsx                   # Router + auth guard
│   ├── index.css                 # Tailwind + custom
│   ├── pages/                    # 8 páginas principales
│   ├── components/               # UI + charts + layout
│   ├── layouts/MainLayout.tsx    # Sidebar + header + demo banner
│   ├── services/apiClient.ts     # Axios singleton + demo mode block
│   ├── services/mockData.ts      # Datos demo (transacciones, webhooks, etc.)
│   ├── types/index.ts            # Tipos compartidos
│   └── hooks/                    # Custom hooks
├── backend/                      # BACKEND (FastAPI + SQLAlchemy)
│   ├── app/
│   │   ├── main.py               # FastAPI factory + lifespan + CORS + rate limit
│   │   ├── core/
│   │   │   ├── config.py         # Pydantic Settings (env vars)
│   │   │   ├── database.py       # SQLAlchemy async + aiosqlite
│   │   │   ├── rate_limit.py     # slowapi limiter
│   │   ├── models/               # 10+ modelos SQLAlchemy
│   │   ├── api/v1/
│   │   │   ├── router.py         # 13 routers incluidos
│   │   │   └── endpoints/        # 14 archivos endpoints
│   │   ├── services/             # 8 servicios (auth, ollama, payments, etc.)
│   │   └── integrations/         # Pey adapter
│   ├── migrations/               # Alembic
│   ├── nexus.db                  # SQLite local (651 MB)
│   └── tests/                    # Pytest suite
└── docs/                         # Documentación extensa
```

---

## 2. Frontend — Inventario Completo

### 2.1 Tecnologías
| Tecnología | Versión | Uso |
|------------|---------|-----|
| React | 19.3.1 | UI |
| TypeScript | 7.0.2 | Tipado |
| Vite | 8.4.3 | Build + Dev server |
| React Router DOM | 7.18.7 | Routing SPA |
| Tailwind CSS | 4.3.5 | Estilos (via @tailwindcss/vite) |
| Recharts | 3.11.3 | Gráficos |
| Axios | 1.22.0 | HTTP client |
| Zustand | 5.1.0 | State management |
| date-fns | 4.4.0 | Fechas |
| lucide-react | 1.91.0 | Iconos |

### 2.2 Páginas Principales (src/pages/)
| Archivo | Ruta | Descripción |
|---------|------|-------------|
| Login.tsx | /login | Auth + modo invitado |
| Dashboard.tsx | /dashboard | KPIs + gráficos |
| MarketIntelligence.tsx | /market-intelligence | Nichos, competencia |
| Products.tsx | /products | Catálogo afiliados |
| Payments.tsx | /payments | Pey/CoDi cobros |
| Research.tsx | /research | Análisis mercado |
| Campaigns.tsx | /campaigns | Campañas marketing |
| Leads.tsx | /leads | Pipeline ventas |

### 2.3 Servicios Frontend
| Archivo | Función |
|---------|---------|
| apiClient.ts | Axios singleton, interceptors JWT, demo mode block, X-Demo-Mode header |
| dashboardService.ts | Llamadas dashboard |
| mockData.ts | 1000+ líneas datos demo (transacciones, webhooks, métricas) |
| formatters.ts | Moneda, fechas, relativas |

### 2.4 Configuración Build
```typescript
// vite.config.ts
server: {
  port: 5173,
  proxy: { '/api': { target: 'http://localhost:8000', changeOrigin: true } }
}
```

### 2.5 Variables Entorno Frontend
| Variable | Desarrollo (.env) | Producción (.env.production) |
|----------|-------------------|------------------------------|
| VITE_API_BASE_URL | http://localhost:8000/api/v1 | /api/v1 |
| VITE_USE_MOCK_DATA | false | false |
| VITE_ENABLE_* | true | true |

---

## 3. Backend — Inventario Completo

### 3.1 Tecnologías (pyproject.toml)
| Dependencia | Versión | Propósito |
|-------------|---------|-----------|
| fastapi | 0.168.x | Framework web |
| uvicorn | 0.57.x | ASGI server |
| sqlalchemy | 2.1.x | ORM async |
| alembic | 1.20.x | Migraciones |
| pydantic | 2.14.x | Validación |
| pydantic-settings | 2.16.x | Config env |
| httpx | 0.29.x | HTTP client async |
| python-jose | 3.5.x | JWT |
| passlib + bcrypt | 1.9.x + 5.1.x | Hash passwords |
| python-multipart | 0.0.34 | Form data |
| aiosqlite | 0.22.x | Driver SQLite async |
| asyncpg | 0.29.x | Driver PostgreSQL async |
| slowapi | 0.1.9 | Rate limiting |
| greenlet | 3.5.x | SQLAlchemy async support |
| email-validator | 2.4.x | Validación email |

### 3.2 Modelos SQLAlchemy (backend/app/models/)
| Archivo | Modelos Principales |
|---------|---------------------|
| base.py | BaseModel (UUID + timestamps), SoftDeleteMixin |
| user.py | User, Workspace, APIKey, UserRole, UserStatus |
| payment.py | Transaction, WebhookEvent, Reconciliation (enums: Status, Provider, Origin) |
| agent.py | Agent, AgentCollaborationEdge, AgentExecutionResult |
| workflow.py | Workflow, WorkflowNode, WorkflowEdge, WorkflowExecution |
| conversation.py | Conversation, Message, Contact, Chatbot |
| market.py | NicheOpportunity, MarketAnalysis, AffiliateProduct, AffiliateNetwork |
| sales.py | PipelineLead, Campaign, LandingPage, Funnel |
| analytics.py | AnalyticsFilters, AnalyticsOverview, ConversionFunnel |
| approval.py | ApprovalRequest, ApprovalStep |
| offer.py | Offer, OfferVariant |

**Patrones comunes:**
- UUID primary keys (PG_UUID)
- Timestamps con timezone (created_at, updated_at)
- Soft delete (deleted_at, is_deleted)
- JSON columns para settings, metadata, permissions
- Relaciones many-to-many vía tablas de asociación
- Workspace isolation en todos los modelos

### 3.3 API Endpoints (13 routers, 14 archivos endpoints)
| Router | Prefijo | Tags | Endpoints Clave |
|--------|---------|------|-----------------|
| auth | /auth | Auth | POST /login, /register, /demo, GET /me |
| health | /health | Health | GET /, /db, /ready, /live, /ollama |
| agents | /agents | Agents | CRUD, collaboration, toggle |
| market | /market | Market Intelligence | Nichos, análisis |
| products_market | /market | Product Discovery | Productos, redes |
| offers | /offers | Offers | CRUD ofertas |
| sales | /sales | Sales | Leads, campañas, landings |
| payments | /payments | Payments | Cobros Pey/CoDi, transacciones, webhooks |
| analytics | /analytics | Analytics | Overview, funnel, breakdown, export |
| ollama | /ollama | Ollama | Status, models, generate, chat |
| webhooks | /webhooks | Webhooks | Genéricos |
| products | /products | Products | Legacy affiliate |
| workflows | /workflows | Workflows | CRUD, ejecución, graph |

### 3.4 Servicios (backend/app/services/)
| Servicio | Dependencias Externas |
|----------|----------------------|
| auth.py | JWT (python-jose), bcrypt, passlib |
| ollama.py | httpx → localhost:11434 |
| market_service.py | httpx → APIs afiliados (AWIN, Amazon) |
| product_service.py | DB only |
| workflow_service.py | DB only |
| agent_service.py | DB only |
| offer_service.py | DB only |
| delegation.py | DB only |

### 3.4 Base de Datos Actual
- **Motor:** SQLite + aiosqlite (`sqlite+aiosqlite:///./nexus.db`)
- **Archivo:** `backend/nexus.db` (651 MB)
- **Migraciones:** Alembic (backend/migrations/)
- **Pool:** AsyncEngine + AsyncSessionLocal

---

## 4. Integraciones Externas

| Servicio | Tipo | Configuración | Estado |
|----------|------|---------------|--------|
| **Ollama** | IA Local | `OLLAMA_BASE_URL=http://localhost:11434` | ⚠️ Localhost only |
| **PEY/CoDi** | Pagos | `PEY_API_KEY`, `PEY_BASE_URL` | Sandbox configurado |
| **AWIN** | Afiliados | `AWIN_API_TOKEN`, `PUBLISHER_ID` | No configurado |
| **Amazon Associates** | Afiliados | `AMAZON_ASSOCIATES_TAG`, keys | No configurado |
| **WhatsApp** | Chat | `WHATSAPP_API_TOKEN`, phone ID | No configurado |

---

## 5. Despliegue Actual

### 4.1 Frontend
- **Plataforma:** Cloudflare Pages
- **URL:** `https://nexusecommerceia.ramrmac.workers.dev`
- **Build:** `npm run build` → `dist/`
- **Proxy API:** Cloudflare Worker (`functions/api/[[path]].js`)

### 4.2 Backend
- **Estado:** NO DESPLEGADO (solo local `localhost:8000`)
- **CORS:** Solo `http://localhost:5173`, `http://127.0.0.1:5173`
- **Base de datos:** SQLite local (`backend/nexus.db`)

### 4.3 Cloudflare Worker Proxy (functions/api/[[path]].js)
```javascript
// Intercepta /api/* → BACKEND_URL/api/v1/*
// BACKEND_URL configurable via env (ej: https://nexus-api.up.railway.app)
// Maneja CORS, preflight OPTIONS, forward headers
```

---

## 5. Funcionalidades — Estado Real vs Simulado

| Módulo | Backend Real | Frontend | Datos Demo | Dependencias Externas |
|--------|--------------|----------|------------|----------------------|
| Auth (login/register/demo) | ✅ JWT completo | ✅ | Usuario demo VIEWER | No |
| Dashboard Summary | ✅ | ✅ | Métricas mock | DB only |
| Market Intelligence | ✅ Endpoints | ✅ | Datos mock | AWIN/Amazon APIs (opcional) |
| Products/Affiliates | ✅ Endpoints | ✅ | Redes mock | APIs afiliadas (opcional) |
| Pipeline/Leads | ✅ Endpoints | ✅ | Datos mock | No |
| Campaigns/Landing | ✅ Endpoints | ✅ | Datos mock | No |
| Workflows/Agents | ✅ Endpoints | ✅ | Ejecución mock | Ollama (opcional) |
| Conversations/Chat | ✅ Endpoints | ✅ | WhatsApp/Ollama mock | WhatsApp/Ollama (opcional) |
| Payments Pey/CoDi | ✅ Endpoints | ✅ | Sandbox mode | PEY API keys |
| Analytics/Reports | ✅ Endpoints | ✅ | Datos mock | DB only |
| Webhooks | ✅ Infraestructura | ⚠️ | Endpoint genérico | URL pública requerida |

---

## 6. Configuración Cloudflare Actual

### 6.1 Frontend (Cloudflare Pages)
- **Proyecto:** Conectado a GitHub
- **Build command:** `npm run build`
- **Output directory:** `dist`
- **Variables de entorno:** `VITE_API_BASE_URL=/api/v1`

### 4.2 Worker Proxy (Functions)
- **Archivo:** `functions/api/[[path]].js`
- **Función:** Proxy `/api/*` → `BACKEND_URL/api/v1/*`
- **Variable requerida:** `BACKEND_URL` en Cloudflare Pages Dashboard

### 4.3 Estado Actual
- ✅ Frontend desplegado en `workers.dev`
- ❌ Backend NO desplegado públicamente
- ❌ `BACKEND_URL` no configurada en Cloudflare Pages
- ❌ CORS backend no incluye `workers.dev`

---

## 7. Variables de Entorno — Resumen

### Frontend (Build-time)
| Variable | Desarrollo | Producción |
|----------|------------|------------|
| VITE_API_BASE_URL | http://localhost:8000/api/v1 | /api/v1 |
| VITE_USE_MOCK_DATA | false | false |
| VITE_ENABLE_ANALYTICS | true | true |
| VITE_ENABLE_CHAT | true | true |
| VITE_ENABLE_PAYMENTS | true | true |

### Backend (Runtime)
| Variable | Desarrollo | Producción (Requerida) |
|----------|------------|------------------------|
| ENVIRONMENT | development | production |
| DEBUG | true | false |
| SECRET_KEY | default inseguro | **Generar: openssl rand -base64 32** |
| CORS_ORIGINS | ["localhost:5173", "127.0.0.1:5173"] | ["https://nexusecommerceia.ramrmac.workers.dev"] |
| DATABASE_URL | sqlite+aiosqlite:///./nexus.db | PostgreSQL (asyncpg) |
| OLLAMA_BASE_URL | http://localhost:11434 | Sidecar o desactivar |
| PEY_SANDBOX | true | false (con credenciales live) |
| PEY_WEBHOOK_PUBLIC_URL | localhost | URL pública backend + /api/v1/payments/webhooks/pey |

---

## 8. Docker — Archivos Existentes

| Archivo | Propósito |
|---------|-----------|
| Dockerfile.frontend | Multi-stage: Node build → Nginx |
| Dockerfile.backend | Multi-stage: Python 3.11 → deps → dev/prod |
| docker-compose.yml | Dev: frontend, backend, PG, Ollama, Redis, Caddy |
| docker-compose.prod.yml | Prod: backend, PG, Ollama opcional |
| nginx.frontend.conf | Proxy /api/* → backend:8000, SPA fallback |
| Caddyfile | Auto-HTTPS local |
| .dockerignore | Excluye node_modules, .env, dist, __pycache__ |

---

## 9. Pruebas y Calidad

| Herramienta | Configuración |
|-------------|---------------|
| TypeScript | `npx tsc -b` (strict mode) |
| Build | `npm run build` → `dist/` |
| Lint | `oxlint` |
| Python Tests | `pytest` (asyncio_mode=auto) |
| Backend Imports | Verificados OK |

---

## 10. Resumen de Bloqueadores para NEXUS-CF-008

| Bloqueador | Impacto | Solución Requerida |
|------------|---------|-------------------|
| **Backend no desplegado** | Frontend no puede autenticar | Desplegar backend en Cloudflare Workers (Python) |
| **SQLite local** | No persistente en Workers | Migrar a Cloudflare D1 |
| **Ollama localhost** | No accesible en Workers | Workers AI / API externa / Desactivar |
| **aiosqlite/asyncpg** | Drivers nativos no compatibles Pyodide | Adaptar a D1 binding |
| **bcrypt/passlib** | Extensiones C no compatibles | Workers-compatible auth |
| **File I/O** | SQLite file, uploads | D1 / R2 bindings |
| **httpx a localhost** | Ollama, PEY webhooks | Fetch API nativo / URLs públicas |
| **slowapi** | Rate limiting en memoria | KV-based rate limiting |

---

## 11. Conclusión Auditoría Fase 0

**Estado:** `AUDITORIA_COMPLETADA`

El repositorio está bien estructurado con separación clara frontend/backend. El código es funcional y probado localmente. La migración a Cloudflare Workers unificado requiere:

1. **Adaptar backend a Python Workers (Pyodide)** - Cambios significativos en DB, crypto, HTTP
2. **Migrar SQLite → Cloudflare D1** - Cambio de driver y dialecto SQL
3. **Reemplazar Ollama local** - Workers AI o proveedor externo
4. **Adaptar autenticación** - Crypto compatible con Pyodide
5. **Unificar en un solo Worker** - ASGI adapter + Static Assets
6. **Configurar Workers Builds** - CI/CD unificado

**Próximo paso:** Fase 1 — Evaluar compatibilidad real de cada dependencia con Python Workers.