# Plan de Implementación — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1 — Estabilización técnica y completado funcional  
**Estado:** Ejecutado (todos los bloques A–M completados)

## Objetivo

Transformar la base actual de Nexus en un sistema local funcional, comprobable y preparado para la siguiente fase, conservando el trabajo existente. No se inició NEXUS-005. No se desplegó en producción. No se realizaron acciones externas.

## Bloques ejecutados (en orden)

| Bloque | Contenido | Resultado |
|--------|-----------|-----------|
| A | Auditoría y checkpoint | Estado inicial documentado; repositorio inspeccionado (Git limpio, commit `24a1635 NEXUS 004`) |
| B | Pruebas y estabilidad | Pytest + pytest-asyncio + httpx instalados; 32 pruebas pasando; base de datos aislada en SQLite en memoria (no se tocó `nexus.db`) |
| C | Corrección TypeScript | 15+ errores corregidos; `vite build` exitoso; quedan 9 errores preexistentes en `charts/index.tsx` (formatter overload de recharts, no afectan al runtime, documentados como no críticos) |
| D | Conexión frontend-backend | `Products.tsx` consume `/api/v1/products` del backend real cuando no está en modo mock; usa `mockData.ts` en modo mock; indica el origen de los datos (`Datos reales del backend` / `Datos simulados`) |
| E | Autenticación y autorización | `get_current_user` requiere token válido (se eliminó el fallback a usuario demo); login verifica credenciales contra BD; registro de usuario + espacio de trabajo; endpoint `/me`; `require_role` para autorización por roles; aislamiento de recursos por organización |
| F | Cliente Ollama | Servicio desacoplado (`app/services/ollama.py`): estado, modelos disponibles, validación de modelo, generación y chat, timeouts, registro de duración/estado sin registrar prompts ni credenciales; verificado contra servicio Ollama real (`qwen3.5:4b`) |
| G | Delegación inteligente | Enrutamiento por tipo de tarea (`qwen3.5:4b` ligera, `qwen3.5:9b` análisis, `qwen2.5-coder:7b` código), validación de salida, registro de cada delegación (tarea, objetivo, modelo, entrada, resultado, estado, duración, errores, validación). Nemotron se orquesta desde PI, no desde el backend |
| H | Agentes funcionales | 3 agentes ejecutables: Research (investigación con Ollama), Product Analysis (reglas explicables, no inventa comisiones ni demanda), Analytics (indicadores, distingue datos reales de simulados). Cada ejecución registrada como `AgentTask` |
| I | Motor de workflows | Definición con nodos/aristas, ejecución paso a paso, estados (PENDING/RUNNING/WAITING_APPROVAL/COMPLETED/FAILED/CANCELLED), reintentos limitados, cancelación, persistencia de ejecuciones. 3 workflows: investigación comercial, análisis de productos, generación de informe |
| J | Aprobaciones humanas | Modelo `Approval`, servicio y endpoints protegidos: crear, listar, obtener, aprobar, rechazar; registro de motivo, aprobador, fecha; no se permite auto-aprobación |
| K | Webhooks y adaptadores | Infraestructura genérica montada (`WebhookEvent`: idempotencia por `event_id`, validación de firma, estado de procesamiento, registro de errores, reintentos controlados). Endpoint `/webhooks/pey`. No se declara ninguna integración externa activa |
| L | Routers y API | Montados: `/auth`, `/approvals`, `/ollama`, `/webhooks`, `/health`, `/products`. Todos con servicio real, esquemas, dependencias de seguridad y pruebas |
| M | Observabilidad | Middleware de ID de correlación (`X-Request-ID`), logging de solicitudes (inicio/fin/error), health de Ollama; endpoints de health: backend, base de datos, Ollama (degradado si no responde) |

## Archivos de código creados

- `backend/app/services/ollama.py`
- `backend/app/services/delegation.py`
- `backend/app/services/agent_service.py`
- `backend/app/services/workflow_service.py`
- `backend/app/services/approval_service.py`
- `backend/app/api/v1/endpoints/ollama.py`
- `backend/app/api/v1/endpoints/approvals.py`
- `backend/tests/test_ollama.py`
- `backend/tests/test_delegation.py`
- `backend/tests/test_agents.py`
- `backend/tests/test_workflows.py`
- `backend/tests/test_approvals.py`
- `backend/tests/test_webhooks.py`

## Archivos de código modificados

- `backend/app/api/v1/router.py` (monta auth, approvals, ollama, webhooks)
- `backend/app/api/v1/endpoints/auth.py` (token requerido, login verifica credenciales, register, /me, require_role)
- `backend/app/api/v1/endpoints/webhooks.py` (selectinload para evitar carga perezosa)
- `backend/app/api/v1/endpoints/health.py` (endpoint /ollama, ready incluye Ollama)
- `backend/app/main.py` (middleware de correlación y logging)
- `backend/app/models/payment.py` (foreign_keys en Reconciliation)
- `backend/app/models/agent.py` (foreign_keys en Agent.tasks / AgentTask.agent)
- `backend/app/models/workflow.py` (añadido WAITING_APPROVAL)
- `backend/app/models/approval.py` (nuevo modelo)
- Frontend: `src/App.tsx`, `src/components/charts/index.tsx`, `src/pages/Dashboard.tsx`, `src/services/mockData.ts`, `src/components/ui/DetailDrawer.tsx`, `src/components/ui/DataTable.tsx`, `src/hooks/index.ts`, `src/layouts/MainLayout.tsx`, `src/pages/Products.tsx`

## Criterios de aceptación (estado)

1. Pruebas automatizadas y se ejecutan correctamente: SÍ (32 pruebas)
2. Backend y SQLite funcionan: SÍ (verificado)
3. Errores de TypeScript corregidos o justificados: SÍ (15+ corregidos; 9 pendientes no críticos documentados)
4. Frontend consume productos desde el backend real: SÍ (modo real / mock coherente)
5. Modo mock con comportamiento coherente: SÍ
6. Autenticación y autorización verificadas: SÍ (pruebas de registro/login/me/401/roles)
7. Cliente de Ollama funciona si el servicio está disponible: SÍ (verificado contra servicio real)
8. Delegación local probada: SÍ (pruebas de delegación contra Ollama)
9. Al menos tres agentes funcionales o bloqueos documentados: SÍ (3 agentes funcionales)
10. Motor de workflows ejecutable: SÍ (3 workflows, pruebas de transiciones y fallos)
11. Aprobaciones con flujo backend verificable: SÍ (pruebas de crear/aprobar/rechazar/auto-aprobación denegada)
12. Endpoints montados con servicios reales: SÍ
13. Webhooks genéricos con validación e idempotencia: SÍ
14. Documentación refleja el estado real: SÍ (este plan + ESTADO_* + INFORME_FINAL)
15. No se perdieron cambios existentes: SÍ (repositorio en commit, árbol limpio, ningún archivo eliminado)

## Estado final de NEXUS-004.1

**APROBADO_CON_RESTRICCIONES** — base local funcional y comprobable, pero las integraciones externas (WhatsApp, Pey/CoDi, redes afiliadas) siguen sin credenciales ni sandbox verificado, y 9 errores de TypeScript preexistentes en `charts/index.tsx` permanecen como pendientes no críticos.
