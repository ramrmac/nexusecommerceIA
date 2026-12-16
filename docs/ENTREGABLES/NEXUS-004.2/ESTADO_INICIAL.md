# Estado Inicial — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2 — Validación de integración y consistencia  
**Punto de partida:** NEXUS-004 y NEXUS-004.1 (ambos APROBADO_CON_RESTRICCIONES)  
**Estado:** EN EJECUCIÓN (Fase A completada)

## 1. Contexto

Se parte de una base donde NEXUS-004.1 reportó 32 pruebas pasando, backend y SQLite funcionales, cliente Ollama operativo, 3 agentes, 3 workflows, aprobaciones, autenticación JWT, webhooks y build del frontend exitoso.

Quedaban dudas sobre:
- Integración HTTP de los módulos (routers definidos vs. montados).
- Consumo real del backend desde el frontend.
- Aislamiento multi-organización.
- Cobertura de pruebas de integración HTTP.

## 2. Estado de routers (Fase A — verificado HTTP-real)

Se levantó el servidor (`uvicorn app.main:app`) y se probaron las rutas contra el backend real. Luego se detuvo.

### Routers montados (accesibles)

| Ruta | Método | Estatus HTTP | Servicio funcional | Nota |
|------|--------|--------------|--------------------|------|
| `/health` | GET | 200 | sí | Backend sano |
| `/api/v1/health/db` | GET | 200 | sí | Base de datos conectada |
| `/api/v1/health/ready` | GET | 200 | sí | database=ok, ollama=ok |
| `/api/v1/health/live` | GET | 200 | sí | alive |
| `/api/v1/health/ollama` | GET | 200 | sí | Ollama disponible |
| `/api/v1/ollama/status` | GET | 200 | sí | Estado de Ollama |
| `/api/v1/ollama/models` | GET | 200 | sí | 5 modelos listados |
| `/api/v1/ollama/generate` | POST | 200 | sí | Generación con qwen3.5:4b (prompt como query) |
| `/api/v1/products` | GET | 200 | sí | 3 productos (demo/hardcodeados) |
| `/api/v1/auth/register` | POST | 201 | sí | Crea usuario + espacio de trabajo |
| `/api/v1/auth/login` | POST | 200 | sí | JWT tras verificar credenciales |
| `/api/v1/auth/login` (credenciales inválidas) | POST | 401 | sí | Credenciales incorrectas |
| `/api/v1/auth/me` | GET | 200 | sí | Perfil con token Bearer válido |
| `/api/v1/auth/me` (sin token) | GET | 401 | sí | Not authenticated |
| `/api/v1/approvals` (sin token) | POST/GET | 401 | sí | Protegido |
| `/api/v1/webhooks/pey` | POST | 200 | sí | Procesado / already_processed (idempotencia) |
| `/api/v1/webhooks/pey` (campos faltantes) | POST | 400 | sí | Missing required fields |
| `/api/v1/webhooks/pey` (timestamp viejo) | POST | 401 | sí | Invalid timestamp (anti-replay) |

### Routers definidos pero NO montados (404)

| Ruta | Método | Estatus HTTP | Archivo existe | Router montado | Nota |
|------|--------|--------------|----------------|----------------|------|
| `/api/v1/agents` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/workflows` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/payments` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/users` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/conversations` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/analytics` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/market` | GET | 404 | sí | NO | Endpoint definido, no accesible |
| `/api/v1/workspaces` | GET | 404 | sí | NO | Endpoint definido, no accesible |

**Conclusión Fase A:** Existe una brecha entre "servicio funcional" (código escrito) y "endpoint accesible" (montado en `router.py`). Solo 6 de 15 módulos de endpoint están montados. Los 9 restantes devuelven 404 a pesar de existir su archivo y servicio.

## 3. Servicios vs. accesibilidad

| Módulo | Archivo | Servicio funcional | Endpoint montado | Accesible HTTP |
|--------|---------|--------------------|------------------|----------------|
| Auth | endpoints/auth.py | sí | sí | sí |
| Health | endpoints/health.py | sí | sí | sí |
| Products | endpoints/products.py | sí | sí | sí |
| Ollama | endpoints/ollama.py | sí | sí | sí |
| Approvals | endpoints/approvals.py | sí | sí | sí |
| Webhooks | endpoints/webhooks.py | sí | sí | sí |
| Agents | endpoints/agents.py | sí | NO | NO (404) |
| Workflows | endpoints/workflows.py | sí | NO | NO (404) |
| Payments | endpoints/payments.py | sí | NO | NO (404) |
| Users | endpoints/users.py | sí | NO | NO (404) |
| Conversations | endpoints/conversations.py | sí | NO | NO (404) |
| Analytics | endpoints/analytics.py | sí | NO | NO (404) |
| Market | endpoints/market.py | sí | NO | NO (404) |
| Workspaces | endpoints/workspaces.py | sí | NO | NO (404) |

## 4. Archivos involucrados

- `backend/app/api/v1/router.py` — define qué routers se montan.
- `backend/app/api/v1/endpoints/*.py` — 15 archivos de endpoints.
- `backend/app/services/*.py` — servicios (ollama, delegation, agent_service, workflow_service, approval_service, auth).
- `backend/app/models/*.py` — modelos de datos.
- `src/services/apiClient.ts` — cliente frontend (pendiente Fase D).
- `src/services/mockData.ts` — datos simulados frontend (pendiente Fase D).

## 5. Riesgos identificados (Fase A)

- Declarar un módulo como "implementado" cuando su router no está montado (404).
- Endpoints de agentes/workflows/pagos/usuarios existen y son funcionales a nivel de servicio pero inaccesibles por HTTP.
- Ollama generate requiere `prompt` como query parameter (no body JSON) — contrato HTTP particular.

## 6. Plan Fase B-F

- Fase B: pruebas HTTP automatizadas (login, sin token, token inválido/expirado, roles, aislamiento, productos, agentes, workflows, aprobaciones, Ollama, webhooks, duplicados, inválidos).
- Fase C: validación de agentes y workflows (persistencia, errores, duración, reintentos, cancelación, espera de aprobación).
- Fase D: frontend y backend (apiClient, mockData, VITE_USE_MOCK_DATA, dos escenarios).
- Fase E: seguridad (roles, aislamiento, CORS, secretos, validación webhooks, idempotencia, auditoría).
- Fase F: TypeScript (`tsc -b`, `vite build`, 9 errores en charts).
- Fase G: correcciones de defectos demostrados.
- Fase H: informes.

---
Estado de cierre al iniciar NEXUS-004.2: EN EJECUCIÓN.
