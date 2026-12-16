# Matriz de Endpoints — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2  
**Método de verificación:** peticiones HTTP reales contra `uvicorn app.main:app` en `http://127.0.0.1:8124` (servidor detenido tras la verificación).  
**Prefijo base:** `/api/v1`

## Leyenda

- `✅` Accesible y funcional (código de estado esperado).
- `❌` No accesible (404: router no montado).
- `🔒` Accesible solo con autenticación (401 sin token).
- `📋` Archivo de endpoint existe, servicio funcional, pero router no montado.

## Endpoints montados y verificados

| # | Ruta | Método | Estatus | Servicio | Observación |
|---|------|--------|---------|----------|-------------|
| 1 | `/health` | GET | 200 ✅ | sí | Backend sano |
| 2 | `/api/v1/health/db` | GET | 200 ✅ | sí | DB conectada |
| 3 | `/api/v1/health/ready` | GET | 200 ✅ | sí | database=ok, ollama=ok |
| 4 | `/api/v1/health/live` | GET | 200 ✅ | sí | alive |
| 5 | `/api/v1/health/ollama` | GET | 200 ✅ | sí | Ollama disponible |
| 6 | `/api/v1/ollama/status` | GET | 200 ✅ | sí | Estado Ollama |
| 7 | `/api/v1/ollama/models` | GET | 200 ✅ | sí | 5 modelos |
| 8 | `/api/v1/ollama/generate` | POST | 200 ✅ | sí | `prompt` como query param |
| 9 | `/api/v1/products` | GET | 200 ✅ | sí | 3 productos demo |
| 10 | `/api/v1/auth/register` | POST | 201 ✅ | sí | Crea usuario + workspace |
| 11 | `/api/v1/auth/login` | POST | 200 ✅ | sí | JWT tras verificar credenciales |
| 12 | `/api/v1/auth/login` (inválidas) | POST | 401 ✅ | sí | Credenciales incorrectas |
| 13 | `/api/v1/auth/me` | GET | 200 🔒 | sí | Con token Bearer válido |
| 14 | `/api/v1/auth/me` | GET | 401 🔒 | sí | Sin token |
| 15 | `/api/v1/approvals` | POST | 401 🔒 | sí | Sin token |
| 16 | `/api/v1/approvals` | GET | 401 🔒 | sí | Sin token |
| 17 | `/api/v1/webhooks/pey` | POST | 200 ✅ | sí | Procesado / already_processed |
| 18 | `/api/v1/webhooks/pey` (faltan campos) | POST | 400 ✅ | sí | Missing required fields |
| 19 | `/api/v1/webhooks/pey` (timestamp viejo) | POST | 401 ✅ | sí | Invalid timestamp (anti-replay) |

## Endpoints definidos pero NO montados (404)

| # | Ruta | Método | Estatus | Archivo | Montado | Observación |
|---|------|--------|---------|---------|---------|-------------|
| 20 | `/api/v1/agents` | GET | 404 ❌ | endpoints/agents.py | NO | Servicio funcional, inaccesible por HTTP |
| 21 | `/api/v1/workflows` | GET | 404 ❌ | endpoints/workflows.py | NO | Servicio funcional, inaccesible por HTTP |
| 22 | `/api/v1/payments` | GET | 404 ❌ | endpoints/payments.py | NO | Servicio funcional, inaccesible por HTTP |
| 23 | `/api/v1/users` | GET | 404 ❌ | endpoints/users.py | NO | Servicio funcional, inaccesible por HTTP |
| 24 | `/api/v1/conversations` | GET | 404 ❌ | endpoints/conversations.py | NO | Servicio funcional, inaccesible por HTTP |
| 25 | `/api/v1/analytics` | GET | 404 ❌ | endpoints/analytics.py | NO | Servicio funcional, inaccesible por HTTP |
| 26 | `/api/v1/market` | GET | 404 ❌ | endpoints/market.py | NO | Servicio funcional, inaccesible por HTTP |
| 27 | `/api/v1/workspaces` | GET | 404 ❌ | endpoints/workspaces.py | NO | Servicio funcional, inaccesible por HTTP |

## Resumen

- Módulos de endpoint con archivo: 15.
- Routers montados: 6 (auth, health, ollama, approvals, webhooks, products).
- Routers no montados: 9 (agents, workflows, payments, users, conversations, analytics, market, workspaces).
- Endpoints accesibles HTTP-real verificados: 19.
- Endpoints que devuelven 404: 9.

## Nota sobre contratos

- `POST /api/v1/ollama/generate` espera `prompt` como **query parameter** (no como body JSON), según la firma del endpoint.
- `POST /api/v1/auth/login` espera `application/x-www-form-urlencoded` (OAuth2 form), no JSON.
- `POST /api/v1/auth/register` espera `application/json`.
