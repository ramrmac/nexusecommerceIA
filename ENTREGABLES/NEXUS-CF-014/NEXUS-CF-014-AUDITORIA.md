# NEXUS-CF-014 — Auditoría Inicial del Backend

**Fecha:** 2025-01-16  
**Proyecto:** Nexus Affiliate Commerce AI  
**URL Producción:** https://nexusecommerceia.ramrmac.workers.dev

---

## 1. Estado Actual del Backend

### Punto de entrada actual
- **Worker principal:** `workers_entry.py` (nativo, sin `workers.asgi`)
- **FastAPI app:** `backend/app/main.py` → `create_app()` 
- **Problema:** `ImportError: cannot import name 'asgi' from 'workers'` — runtime Python Workers no expone `workers.asgi`

### Arquitectura actual
```
Usuario → Cloudflare Worker (Python nativo)
   ├── /health, /health/db → Endpoints nativos implementados
   ├── /api/v1/* → 501 Not Implemented (requiere workers.asgi)
   └── /* → Frontend React (Workers Static Assets)
```

### Bindings configurados (wrangler.toml)
| Binding | Tipo | Valor |
|---------|------|-------|
| DB | D1 | nexus-db (6d1bbcdd-ec6a-439b-863a-dec229180aac) |
| RATE_LIMIT_KV | KV | 10e2c13940624328ac83b586b2fec6cc |
| AI | Workers AI | Disponible |
| ASSETS | Static Assets | dist/ (SPA fallback) |

### Variables de entorno
```toml
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "false"
PEY_BASE_URL = "https://api.pey.mx"
OLLAMA_DEFAULT_MODEL = "@cf/meta/llama-3-8b-instruct"
```

---

## 2. Inventario de Endpoints API v1

### Tabla Maestra de Endpoints

| Método | Ruta | Módulo | Auth | Permisos | BD/Operaciones | Estado |
|--------|------|--------|------|----------|----------------|--------|
| **Auth** |
| POST | `/api/v1/auth/login` | auth.py | Pública | - | users (verify pwd) | ✅ Implementado |
| POST | `/api/v1/auth/register` | auth.py | Pública | - | users, workspaces (create) | ✅ Implementado |
| POST | `/api/v1/auth/demo` | auth.py | Pública | - | (virtual user) | ✅ Implementado |
| GET | `/api/v1/auth/me` | auth.py | JWT | Usuario activo | users | ✅ Implementado |
| **Health** |
| GET | `/api/v1/health/` | health.py | Pública | - | - | ✅ Implementado |
| GET | `/api/v1/health/db` | health.py | Pública | - | D1 (SELECT 1) | ✅ Implementado |
| GET | `/api/v1/health/ready` | health.py | Pública | - | D1, Ollama | ✅ Implementado |
| GET | `/api/v1/health/ollama` | health.py | Pública | - | Ollama client | ✅ Implementado |
| GET | `/api/v1/health/live` | health.py | Pública | - | - | ✅ Implementado |
| **Users** |
| GET | `/api/v1/users/me` | users.py | JWT | Usuario activo | users | ✅ Implementado |
| GET | `/api/v1/users` | users.py | JWT | Admin | users (paginated) | ✅ Implementado |
| GET | `/api/v1/users/{id}` | users.py | JWT | Admin/Propio | users | ✅ Implementado |
| PATCH | `/api/v1/users/{id}` | users.py | JWT | Admin/Propio | users (update) | ✅ Implementado |
| DELETE | `/api/v1/users/{id}` | users.py | JWT | Admin | users (soft delete) | ✅ Implementado |
| **Workspaces** |
| GET | `/api/v1/workspaces/me` | workspaces.py | JWT | Usuario activo | workspaces (user's) | ✅ Implementado |
| GET | `/api/v1/workspaces` | workspaces.py | JWT | Admin | workspaces (paginated) | ✅ Implementado |
| POST | `/api/v1/workspaces` | workspaces.py | JWT | Admin | workspaces (create) | ✅ Implementado |
| GET | `/api/v1/workspaces/{id}` | workspaces.py | JWT | Miembro | workspaces | ✅ Implementado |
| PATCH | `/api/v1/workspaces/{id}` | workspaces.py | JWT | Admin | workspaces (update) | ✅ Implementado |
| POST | `/api/v1/workspaces/{id}/members` | workspaces.py | JWT | Admin | user_workspace (add) | ✅ Implementado |
| DELETE | `/api/v1/workspaces/{id}/members/{user_id}` | workspaces.py | JWT | Admin | user_workspace (remove) | ✅ Implementado |
| **Products (demo)** |
| GET | `/api/v1/products` | products.py | JWT | - | (hardcoded demo) | ⚠️ Solo demo |
| **Market Intelligence** |
| POST | `/api/v1/market/research` | market.py | JWT | Miembro workspace | research_tasks (create) | ✅ Implementado |
| GET | `/api/v1/market/research` | market.py | JWT | Miembro workspace | research_tasks (list) | ✅ Implementado |
| GET | `/api/v1/market/research/{id}` | market.py | JWT | Miembro workspace | research_tasks (get) | ✅ Implementado |
| PATCH | `/api/v1/market/research/{id}` | market.py | JWT | Miembro workspace | research_tasks (update) | ✅ Implementado |
| POST | `/api/v1/market/research/{id}/opportunity` | market.py | JWT | Miembro workspace | research_tasks (link) | ✅ Implementado |
| **Products Market** |
| GET | `/api/v1/market/niches` | products_market.py | JWT | Miembro workspace | market_niches (list) | ✅ Implementado |
| POST | `/api/v1/market/niches` | products_market.py | JWT | Miembro workspace | market_niches (create) | ✅ Implementado |
| GET | `/api/v1/market/niches/{id}` | products_market.py | JWT | Miembro workspace | market_niches (get) | ✅ Implementado |
| PATCH | `/api/v1/market/niches/{id}` | products_market.py | JWT | Miembro workspace | market_niches (update) | ✅ Implementado |
| DELETE | `/api/v1/market/niches/{id}` | products_market.py | JWT | Miembro workspace | market_niches (delete) | ✅ Implementado |
| **Offers** |
| GET | `/api/v1/offers` | offers.py | JWT | Miembro workspace | offers (list) | ✅ Implementado |
| POST | `/api/v1/offers` | offers.py | JWT | Miembro workspace | offers (create) | ✅ Implementado |
| GET | `/api/v1/offers/{id}` | offers.py | JWT | Miembro workspace | offers (get) | ✅ Implementado |
| PATCH | `/api/v1/offers/{id}` | offers.py | JWT | Miembro workspace | offers (update) | ✅ Implementado |
| DELETE | `/api/v1/offers/{id}` | offers.py | JWT | Miembro workspace | offers (delete) | ✅ Implementado |
| **Sales** |
| GET | `/api/v1/sales/leads` | sales.py | JWT | Miembro workspace | leads (list) | ✅ Implementado |
| POST | `/api/v1/sales/leads` | sales.py | JWT | Miembro workspace | leads (create) | ✅ Implementado |
| GET | `/api/v1/sales/leads/{id}` | sales.py | JWT | Miembro workspace | leads (get) | ✅ Implementado |
| PATCH | `/api/v1/sales/leads/{id}` | sales.py | JWT | Miembro workspace | leads (update) | ✅ Implementado |
| DELETE | `/api/v1/sales/leads/{id}` | sales.py | JWT | Miembro workspace | leads (delete) | ✅ Implementado |
| GET | `/api/v1/sales/campaigns` | sales.py | JWT | Miembro workspace | campaigns (list) | ✅ Implementado |
| POST | `/api/v1/sales/campaigns` | sales.py | JWT | Miembro workspace | campaigns (create) | ✅ Implementado |
| GET | `/api/v1/sales/campaigns/{id}` | sales.py | JWT | Miembro workspace | campaigns (get) | ✅ Implementado |
| PATCH | `/api/v1/sales/campaigns/{id}` | sales.py | JWT | Miembro workspace | campaigns (update) | ✅ Implementado |
| DELETE | `/api/v1/sales/campaigns/{id}` | sales.py | JWT | Miembro workspace | campaigns (delete) | ✅ Implementado |
| GET | `/api/v1/sales/contacts` | sales.py | JWT | Miembro workspace | contacts (list) | ✅ Implementado |
| POST | `/api/v1/sales/contacts` | sales.py | JWT | Miembro workspace | contacts (create) | ✅ Implementado |
| GET | `/api/v1/sales/contacts/{id}` | sales.py | JWT | Miembro workspace | contacts (get) | ✅ Implementado |
| PATCH | `/api/v1/sales/contacts/{id}` | sales.py | JWT | Miembro workspace | contacts (update) | ✅ Implementado |
| DELETE | `/api/v1/sales/contacts/{id}` | sales.py | JWT | Miembro workspace | contacts (delete) | ✅ Implementado |
| **Payments** |
| POST | `/api/v1/payments/cobros` | payments.py | JWT (no demo) | Miembro workspace | transactions (create) | ✅ Implementado (mock Pey) |
| GET | `/api/v1/payments/cobros/{ref}` | payments.py | JWT | Miembro workspace | transactions (get) | ✅ Implementado |
| GET | `/api/v1/payments/transactions` | payments.py | JWT | Miembro workspace | transactions (list) | ✅ Implementado |
| GET | `/api/v1/payments/webhooks` | payments.py | JWT | Miembro workspace | webhook_events (list) | ✅ Implementado |
| GET | `/api/v1/payments/reconciliations` | payments.py | JWT | Miembro workspace | reconciliations (list) | ✅ Implementado |
| POST | `/api/v1/payments/webhooks/pey` | payments.py | Pública (webhook) | - | webhook_events, transactions | ✅ Implementado |
| **Analytics** |
| GET | `/api/v1/analytics/dashboard/summary` | analytics.py | JWT | Miembro workspace | Multi-table aggregation | ✅ Implementado |
| POST | `/api/v1/analytics/overview` | analytics.py | JWT | Miembro workspace | Multi-table aggregation | ✅ Implementado |
| POST | `/api/v1/analytics/funnel` | analytics.py | JWT | Miembro workspace | Multi-table aggregation | ✅ Implementado |
| POST | `/api/v1/analytics/breakdown` | analytics.py | JWT | Miembro workspace | Multi-table aggregation | ✅ Implementado |
| POST | `/api/v1/analytics/export` | analytics.py | JWT | Miembro workspace | Multi-table aggregation | ✅ Implementado |
| GET | `/api/v1/analytics/snapshots` | analytics.py | JWT | Miembro workspace | analytics_snapshots (list) | ✅ Implementado |
| POST | `/api/v1/analytics/snapshots` | analytics.py | JWT | Miembro workspace | analytics_snapshots (create) | ✅ Implementado |
| GET | `/api/v1/analytics/reports` | analytics.py | JWT | Miembro workspace | reports (list) | ✅ Implementado |
| POST | `/api/v1/analytics/reports` | analytics.py | JWT | Miembro workspace | reports (create) | ✅ Implementado |
| GET | `/api/v1/analytics/reports/{id}` | analytics.py | JWT | Miembro workspace | reports (get) | ✅ Implementado |
| **Agents** |
| GET | `/api/v1/agents` | agents.py | JWT | Miembro workspace | agents (list) | ✅ Implementado |
| POST | `/api/v1/agents` | agents.py | JWT | Admin | agents (create) | ✅ Implementado |
| GET | `/api/v1/agents/{id}` | agents.py | JWT | Miembro workspace | agents (get) | ✅ Implementado |
| PATCH | `/api/v1/agents/{id}` | agents.py | JWT | Admin | agents (update) | ✅ Implementado |
| DELETE | `/api/v1/agents/{id}` | agents.py | JWT | Admin | agents (delete) | ✅ Implementado |
| POST | `/api/v1/agents/{id}/toggle` | agents.py | JWT | Admin | agents (toggle) | ✅ Implementado |
| GET | `/api/v1/agents/collaboration` | agents.py | JWT | Miembro workspace | agents (graph) | ✅ Implementado |
| **Conversations** |
| GET | `/api/v1/conversations` | conversations.py | JWT | Miembro workspace | conversations (list) | ✅ Implementado |
| POST | `/api/v1/conversations` | conversations.py | JWT | Miembro workspace | conversations (create) | ✅ Implementado |
| GET | `/api/v1/conversations/{id}` | conversations.py | JWT | Miembro workspace | conversations (get) | ✅ Implementado |
| PATCH | `/api/v1/conversations/{id}` | conversations.py | JWT | Miembro workspace | conversations (update) | ✅ Implementado |
| DELETE | `/api/v1/conversations/{id}` | conversations.py | JWT | Miembro workspace | conversations (delete) | ✅ Implementado |
| POST | `/api/v1/conversations/{id}/messages` | conversations.py | JWT | Miembro workspace | messages (create) | ✅ Implementado |
| GET | `/api/v1/conversations/{id}/messages` | conversations.py | JWT | Miembro workspace | messages (list) | ✅ Implementado |
| POST | `/api/v1/conversations/{id}/transfer` | conversations.py | JWT | Miembro workspace | conversations (transfer) | ✅ Implementado |
| GET | `/api/v1/contacts` | conversations.py | JWT | Miembro workspace | contacts (list) | ✅ Implementado |
| GET | `/api/v1/chatbots` | conversations.py | JWT | Miembro workspace | chatbots (list) | ✅ Implementado |
| **Workflows** |
| GET | `/api/v1/workflows` | workflows.py | JWT | Miembro workspace | workflows (list) | ✅ Implementado |
| POST | `/api/v1/workflows` | workflows.py | JWT | Admin | workflows (create) | ✅ Implementado |
| GET | `/api/v1/workflows/{id}` | workflows.py | JWT | Miembro workspace | workflows (get) | ✅ Implementado |
| PATCH | `/api/v1/workflows/{id}` | workflows.py | JWT | Admin | workflows (update) | ✅ Implementado |
| DELETE | `/api/v1/workflows/{id}` | workflows.py | JWT | Admin | workflows (delete) | ✅ Implementado |
| POST | `/api/v1/workflows/{id}/execute` | workflows.py | JWT | Miembro workspace | workflow_executions (create) | ✅ Implementado |
| GET | `/api/v1/workflows/executions/{id}` | workflows.py | JWT | Miembro workspace | workflow_executions (get) | ✅ Implementado |
| **Approvals** |
| GET | `/api/v1/approvals` | approvals.py | JWT | Miembro workspace | approvals (list) | ✅ Implementado |
| POST | `/api/v1/approvals` | approvals.py | JWT | Miembro workspace | approvals (create) | ✅ Implementado |
| GET | `/api/v1/approvals/{id}` | approvals.py | JWT | Miembro workspace | approvals (get) | ✅ Implementado |
| PATCH | `/api/v1/approvals/{id}` | approvals.py | JWT | Aprobador | approvals (update) | ✅ Implementado |
| **Webhooks** |
| GET | `/api/v1/webhooks` | webhooks.py | JWT | Miembro workspace | webhook_endpoints (list) | ✅ Implementado |
| POST | `/api/v1/webhooks` | webhooks.py | JWT | Admin | webhook_endpoints (create) | ✅ Implementado |
| GET | `/api/v1/webhooks/{id}` | webhooks.py | JWT | Miembro workspace | webhook_endpoints (get) | ✅ Implementado |
| PATCH | `/api/v1/webhooks/{id}` | webhooks.py | JWT | Admin | webhook_endpoints (update) | ✅ Implementado |
| DELETE | `/api/v1/webhooks/{id}` | webhooks.py | JWT | Admin | webhook_endpoints (delete) | ✅ Implementado |
| POST | `/api/v1/webhooks/{id}/test` | webhooks.py | JWT | Admin | webhook_endpoints (test) | ✅ Implementado |
| **Ollama (degradado)** |
| POST | `/api/v1/ollama/generate` | ollama.py | JWT | Miembro workspace | Workers AI / Ollama | ⚠️ Requiere migración a Workers AI |
| POST | `/api/v1/ollama/chat` | ollama.py | JWT | Miembro workspace | Workers AI / Ollama | ⚠️ Requiere migración a Workers AI |
| GET | `/api/v1/ollama/models` | ollama.py | JWT | Miembro workspace | Workers AI / Ollama | ⚠️ Requiere migración a Workers AI |

---

## 3. Modelos de Datos (SQLAlchemy → D1)

### Tablas principales (definidas en `database_d1.py`)

| Tabla | PK | FKs | Descripción |
|-------|-----|-----|-------------|
| `users` | id (BLOB) | workspace_id (user_workspace) | Usuarios del sistema |
| `workspaces` | id (BLOB) | owner_id → users.id | Espacios de trabajo/organizaciones |
| `user_workspace` | (user_id, workspace_id) | user_id, workspace_id | Many-to-many usuarios-workspaces |
| `api_keys` | id (BLOB) | user_id, workspace_id | API Keys servicio-a-servicio |
| `approvals` | id (BLOB) | workspace_id, requester_id, approver_id | Flujo de aprobaciones |
| `market_niches` | id (BLOB) | workspace_id | Nichos de mercado |
| `products` | id (BLOB) | workspace_id | Productos afiliados |
| `offers` | id (BLOB) | workspace_id | Ofertas comerciales |
| `audit_logs` | id (BLOB) | workspace_id, user_id | Auditoría |
| `research_tasks` | id (BLOB) | workspace_id | Tareas de investigación |
| `leads` | id (BLOB) | workspace_id, campaign_id, assigned_to | Leads CRM |
| `campaigns` | id (BLOB) | workspace_id | Campañas de ventas |
| `contacts` | id (BLOB) | workspace_id | Contactos CRM |
| `transactions` | id (BLOB) | workspace_id | Transacciones de pago |
| `webhook_events` | id (BLOB) | workspace_id, transaction_id | Eventos webhook |
| `reconciliations` | id (BLOB) | workspace_id, internal_transaction_id | Conciliaciones |
| `analytics_snapshots` | id (BLOB) | workspace_id | Snapshots analíticos |
| `reports` | id (BLOB) | workspace_id | Reportes generados |
| `agents` | id (BLOB) | workspace_id | Agentes IA |
| `conversations` | id (BLOB) | workspace_id | Conversaciones |
| `messages` | id (BLOB) | conversation_id, user_id | Mensajes |
| `chatbots` | id (BLOB) | workspace_id | Chatbots |
| `workflows` | id (BLOB) | workspace_id | Workflows automatización |
| `workflow_executions` | id (BLOB) | workflow_id, workspace_id | Ejecuciones workflows |

**Nota:** Todas las tablas usan UUID como BLOB(16) y timestamps como TEXT ISO 8601. Integridad referencial con ON DELETE CASCADE/SET NULL.

---

## 4. Autenticación y Autorización

### Implementación actual (`crypto.py`)
- **JWT:** HS256 via Web Crypto API (compatible Workers)
- **Password Hash:** PBKDF2-SHA256 (100,000 iteraciones) via Web Crypto API
- **Fallback local:** bcrypt (passlib) / PBKDF2 manual
- **Token demo:** Claim `is_demo: true`, email `demo@nexus.local`

### Roles
| Rol | Permisos |
|-----|----------|
| ADMIN | Acceso total al workspace |
| MANAGER | Gestión operativa |
| OPERATOR | Operaciones estándar |
| VIEWER | Solo lectura |
| DEVELOPER | Acceso técnico |

### Middleware de auth
- `get_current_user` → Valida JWT, retorna User (o demo virtual)
- `require_role([roles])` → Verifica rol
- `require_not_demo()` → Bloquea operaciones en modo demo

---

## 5. Rate Limiting

### Implementación (`rate_limit_kv.py`)
- **Backend:** Cloudflare KV (`RATE_LIMIT_KV`)
- **Algoritmo:** Fixed window con contador
- **Key:** `ratelimit:{ip}` o custom
- **Límites aplicados:**
  - Login: 5/min
  - Register: 3/min
  - Demo: 10/min
  - API general: 60/min (configurable)

---

## 6. Integraciones Externas

### Pey (Pagos CoDi)
- **Estado:** Mock service (`MockPeyService`)
- **Endpoints reales:** No configurados (requiere credenciales)
- **Webhook:** `/api/v1/payments/webhooks/pey` implementado
- **Importante:** No marcar pagado sin confirmación oficial verificable

### Ollama / Workers AI
- **Actual:** Cliente Ollama local (`ollama_client.py`)
- **Producción:** Debe migrar a Workers AI binding (`AI`)
- **Modelo configurado:** `@cf/meta/llama-3-8b-instruct`
- **Disponibilidad:** Verificar modelos compatibles en plan actual

---

## 7. Frontend (React + Vite)

### Configuración
- **API Base:** `/api/v1` (VITE_API_BASE_URL)
- **Mock mode:** VITE_USE_MOCK_DATA (default: true)
- **Demo mode:** localStorage `nexus_demo_mode`
- **Auth token:** localStorage `nexus_auth_token`

### Endpoints consumidos (desde `apiClient.ts`)
| Categoría | Endpoints |
|-----------|-----------|
| Dashboard | GET `/dashboard/summary?range=` |
| Market | GET/POST `/market/niches`, `/market/analyze` |
| Products | GET `/products`, `/products/:id`, `/products/networks` |
| Pipeline | GET/PATCH `/pipeline/leads` |
| Agents | GET/POST `/agents`, `/agents/collaboration` |
| Workflows | CRUD `/workflows`, `/workflows/:id/execute` |
| Conversations | CRUD `/conversations`, `/contacts`, `/chatbots` |
| Payments | POST `/payments/cobros`, GET `/payments/*` |
| Analytics | POST `/analytics/overview`, `/analytics/funnel`, `/analytics/breakdown`, `/analytics/export` |
| Admin | GET `/admin/integrations`, `/admin/users`, `/admin/audit` |

---

## 8. Bloqueadores y Riesgos Identificados

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| `workers.asgi` no existe | API completa inaccesible | Migrar a TypeScript/Hono nativo |
| Pey sin credenciales reales | Pagos no funcionales | Mantener mock, documentar limitación |
| Ollama local no disponible en Workers | IA degradada | Migrar a Workers AI binding |
| bcrypt/passlib no compatible Workers | Hash passwords | Usar PBKDF2 Web Crypto (ya implementado en crypto.py) |
| D1 migrations automáticas | Pérdida datos | Backup antes de cambios, migraciones manuales |
| Rate limiting KV | Límite requests | Documentar límites, monitorear uso |

---

## 9. Decisiones de Migración

### Fase A - Auditoría (ESTE DOCUMENTO) ✅
### Fase B - Infraestructura TypeScript/Hono
- Crear `src/index.ts` entry point
- Configurar Hono con bindings D1, KV, AI, ASSETS
- Implementar router `/api/v1/*`

### Fase C - Autenticación
- Portar `WebCryptoJWT` y `WebCryptoHash` a TypeScript (Web Crypto API nativa)
- Implementar middleware auth Hono
- Mantener compatibilidad hashes PBKDF2 existentes

### Fase D - Endpoints por prioridad
1. **Críticos:** Auth, Health, Users, Workspaces
2. **Core:** Products, Market, Offers, Sales
3. **Pagos:** Payments (mock Pey), Webhooks
4. **Analytics:** Dashboard, Reports
5. **IA/Agentes:** Agents, Conversations, Workflows
6. **Admin:** Approvals, Webhooks config

### Fase E - Frontend Integration
- Verificar `VITE_API_BASE_URL=/api/v1`
- Probar login, dashboard, navegación completa
- Eliminar dependencias localhost

### Fase F - Validación y Deploy
- Tests unitarios e integración
- Deploy a staging → producción

---

## 10. Resumen de Cobertura

| Categoría | Endpoints | Implementados | Pendientes Migración |
|-----------|-----------|---------------|---------------------|
| Auth | 4 | 4 | 4 |
| Health | 5 | 5 | 5 |
| Users | 5 | 5 | 5 |
| Workspaces | 7 | 7 | 7 |
| Products | 1 | 1 (demo) | 1 |
| Market | 5 | 5 | 5 |
| Products Market | 5 | 5 | 5 |
| Offers | 5 | 5 | 5 |
| Sales | 12 | 12 | 12 |
| Payments | 6 | 6 | 6 |
| Analytics | 10 | 10 | 10 |
| Agents | 7 | 7 | 7 |
| Conversations | 10 | 10 | 10 |
| Workflows | 7 | 7 | 7 |
| Approvals | 5 | 5 | 5 |
| Webhooks | 6 | 6 | 6 |
| Ollama | 3 | 3 | 3 (→ Workers AI) |
| **TOTAL** | **103** | **103** | **103** |

---

**Conclusión:** El backend Python está funcionalmente completo pero **no desplegable en producción** por la ausencia de `workers.asgi`. La migración a TypeScript/Hono es el único camino viable para Cloudflare Workers nativo. Todos los contratos de API, modelos de datos, auth y integraciones están documentados y listos para portarse.