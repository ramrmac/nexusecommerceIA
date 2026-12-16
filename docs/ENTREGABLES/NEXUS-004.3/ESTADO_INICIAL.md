# Estado Inicial — NEXUS-004.3

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.3 — Cierre técnico, API y seguridad  
**Punto de partida:** NEXUS-004, NEXUS-004.1, NEXUS-004.2 (todos APROBADO_CON_RESTRICCIONES)  
**Estado:** EN EJECUCIÓN (Fase A — Auditoría de API en curso)

## 1. Contexto

Se parte de una base donde las tres fases anteriores cerraron con APROBADO_CON_RESTRICCIONES. Persisten estas restricciones:

1. Los routers de agents, workflows, payments, users, conversations, analytics, market y workspaces responden 404 (no montados en router.py).
2. No está demostrada la disponibilidad HTTP de los agentes y workflows.
3. La SECRET_KEY predeterminada es insegura para producción.
4. El frontend almacena tokens en localStorage.
5. Existen nueve errores TypeScript en charts/index.tsx.
6. El recuento de pruebas puede incluir solapamientos.

## 2. Estado de routers (verificado previamente en NEXUS-004.2)

### Routers montados y accesibles (6 de 15 módulos)

| Módulo | Archivo | Router montado | Accesible HTTP | Autenticación |
|--------|---------|----------------|----------------|---------------|
| Auth | endpoints/auth.py | sí | sí | sí (JWT) |
| Health | endpoints/health.py | sí | sí | no (público) |
| Products | endpoints/products.py | sí | sí | no |
| Ollama | endpoints/ollama.py | sí | sí | no |
| Approvals | endpoints/approvals.py | sí | sí | sí (JWT + roles) |
| Webhooks | endpoints/webhooks.py | sí | sí | no |

### Routers definidos pero NO montados (9 de 15 módulos → 404)

| Módulo | Archivo | Router montado | Accesible HTTP | Autenticación |
|--------|---------|----------------|----------------|---------------|
| Agents | endpoints/agents.py | NO | NO (404) | — |
| Workflows | endpoints/workflows.py | NO | NO (404) | — |
| Payments | endpoints/payments.py | NO | NO (404) | — |
| Users | endpoints/users.py | NO | NO (404) | — |
| Conversations | endpoints/conversations.py | NO | NO (404) | — |
| Analytics | endpoints/analytics.py | NO | NO (404) | — |
| Market | endpoints/market.py | NO | NO (404) | — |
| Workspaces | endpoints/workspaces.py | NO | NO (404) | — |
| Sales | endpoints/sales.py | NO | NO (404) | — |

## 3. Servicios existentes

| Servicio | Archivo | Existe |
|----------|---------|--------|
| Ollama | app/services/ollama.py | sí |
| Delegation | app/services/delegation.py | sí |
| Agent service | app/services/agent_service.py | sí |
| Workflow service | app/services/workflow_service.py | sí |
| Approval service | app/services/approval_service.py | sí |
| Auth service | app/services/auth.py | sí |

## 4. Modelos existentes

| Modelo | Archivo | Existe |
|--------|---------|--------|
| Agent | app/models/agent.py | sí |
| Workflow | app/models/workflow.py | sí |
| Payment | app/models/payment.py | sí |
| User | app/models/user.py | sí |
| Approval | app/models/approval.py | sí |
| Analytics | app/models/analytics.py | sí |
| Conversation | app/models/conversation.py | sí |
| Market | app/models/market.py | sí |
| Workspace | app/models/user.py (Workspace) | sí |
| Audit | app/models/audit.py | sí |
| Sales | app/models/sales.py | sí |

## 5. Pruebas existentes (NEXUS-004.2)

Total acumulado: 75 pruebas pasando (test_health, test_db, test_products, test_auth, test_ollama, test_delegation, test_agents, test_workflows, test_approvals, test_webhooks, test_http_integration, test_agents_workflows_validation).

## 6. Riesgos conocidos (punto de partida)

| # | Riesgo | Severidad |
|---|--------|-----------|
| 1 | 9 routers no montados (404) | Alta |
| 2 | SECRET_KEY por defecto de desarrollo | Alta (producción) |
| 3 | Tokens en localStorage | Media |
| 4 | 9 errores TypeScript en charts/index.tsx | Baja (no afecta runtime) |
| 5 | Recuento de pruebas con posibles solapamientos | Baja |

## 7. Plan de ejecución (Fases A–H)

| Fase | Contenido | Estado |
|------|-----------|--------|
| A | Auditoría de API | EN CURSO |
| B | API de agentes y workflows | PENDIENTE |
| C | Seguridad | PENDIENTE |
| D | TypeScript | PENDIENTE |
| E | Pruebas y recuento | PENDIENTE |
| F | Frontend | PENDIENTE |
| G | Correcciones y regresión | PENDIENTE |
| H | Documentación | PENDIENTE |

## 8. Reglas aplicadas

- No se reiniciaron fases anteriores.
- No se reconstruyeron módulos.
- No se eliminó archivo existente.
- No se modificaron credenciales.
- No se sobrescribió `.env`.
- No se reinicializó `nexus.db`.
- No se descartaron cambios existentes.
- No se implementaron integraciones externas reales.
- No se ejecutaron transacciones ni se enviaron mensajes.
- No se inició NEXUS-005.
