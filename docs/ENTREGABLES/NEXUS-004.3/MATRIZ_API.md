# Matriz de API — NEXUS-004.3

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.3 — Fase A — Auditoría de API (actualizada)  
**Prefijo base:** `/api/v1`

## Leyenda

- `✅` Montado y accesible (verificado HTTP-real).
- `❌` No montado (404).
- `🔒` Requiere autenticación (401 sin token).

## Endpoints montados tras NEXUS-004.3 (8 de 15 módulos)

| # | Módulo | Ruta | Métodos | Estatus | Autenticación | Aislamiento org. |
|---|--------|------|---------|---------|---------------|------------------|
| 1 | Auth | `/auth/*` | POST login, POST register, GET me | ✅ | 🔒 | Sí |
| 2 | Health | `/health/*` | GET /, /db, /ready, /live, /ollama | ✅ | No | Sí (db) |
| 3 | Products | `/products` | GET | ✅ | No | No |
| 4 | Ollama | `/ollama/*` | GET status, models, POST generate | ✅ | No | No |
| 5 | Approvals | `/approvals/*` | POST, GET, POST approve, POST reject | ✅ | 🔒 | Sí |
| 6 | Webhooks | `/webhooks/pey` | POST | ✅ | No | Sí |
| 7 | Agents | `/agents/*` | GET list, POST create, GET/by-id, PATCH, DELETE | ✅ | 🔒 | Sí |
| 8 | Workflows | `/workflows/*` | GET list, POST create, GET/by-id, PATCH, DELETE | ✅ | 🔒 | Sí |

## Endpoints definidos pero NO montados (7 de 15 módulos → 404)

| # | Módulo | Archivo | Montado | Accesible | Motivo |
|---|--------|---------|---------|-----------|--------|
| 9 | Payments | endpoints/payments.py | NO | ❌ (404) | Sin pruebas HTTP, adaptadores externos pendientes |
| 10 | Users | endpoints/users.py | NO | ❌ (404) | Sin pruebas HTTP montadas |
| 11 | Conversations | endpoints/conversations.py | NO | ❌ (404) | Sin pruebas HTTP montadas |
| 12 | Analytics | endpoints/analytics.py | NO | ❌ (404) | Sin pruebas HTTP montadas |
| 13 | Market | endpoints/market.py | NO | ❌ (404) | Sin pruebas HTTP montadas |
| 14 | Workspaces | endpoints/workspaces.py | NO | ❌ (404) | Sin pruebas HTTP montadas |
| 15 | Sales | endpoints/sales.py | NO | ❌ (404) | Sin pruebas HTTP montadas |

## Resumen

- Módulos con archivo de endpoint: 15
- Routers montados: 8 (auth, health, products, ollama, approvals, webhooks, agents, workflows)
- Routers no montados: 7 (payments, users, conversations, analytics, market, workspaces, sales)
- Endpoints accesibles HTTP-real verificados: todos los montados (200 con token, 401 sin token)

## Contratos verificados

- `GET /api/v1/agents`: 200 con token, 401 sin token. Respuesta: `{items, total, page, page_size, total_pages}`.
- `GET /api/v1/workflows`: 200 con token, 401 sin token. Respuesta: `{items, total, page, page_size, total_pages}`.
- Ambos requieren `workspace_id` del usuario autenticado (aislamiento por organización).
- Ambos rechazan acceso sin token con 401.
