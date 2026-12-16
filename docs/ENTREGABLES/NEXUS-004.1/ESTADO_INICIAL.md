# Estado Inicial — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1 — Estabilización técnica y completado funcional  
**Punto de partida:** Informes de NEXUS-004 (`RECUPERACION_NEXUS_004.md`, `INFORME_FINAL_NEXUS_004.md`)

## 1. Estado encontrado (verificado por inspección directa)

### Git y repositorio
- Último commit: `24a1635 NEXUS 004` (todos los cambios de NEXUS-004 ya confirmados).
- Estado de trabajo limpio (`git status --short` vacío).
- No hay cambios sin confirmar pendientes.

### Backend
- Framework: FastAPI 0.168.1, Python 3.11.
- ORM: SQLAlchemy 2.1.10 asíncrono + SQLite (`backend/nexus.db`).
- Configuración: Pydantic Settings (`backend/app/core/config.py`).
- Arranque: verificable (`uvicorn app.main:app`).
- Endpoints montados en `router.py`: solo `/health` y `/products`.
- Endpoints definidos pero NO montados (404): agentes, workflows, webhooks, pagos, conversaciones, usuarios, analítica, market, sales, workspaces, auth.
- Endpoint `/products`: datos hardcodeados (demo), no persiste en BD.
- `auth.py`: existe, pero `get_current_user` hace fallback a `DEMO_USER_CONTEXT` cuando no hay token válido (permitiría acceso sin autenticar).
- Servicios: `app/services/auth.py` existe (hash, JWT, decode). No hay `app/services/ollama.py`, `app/services/agent_service.py`, `app/services/workflow_service.py`, `app/services/approval_service.py`, `app/services/webhook_service.py`.
- Modelos existentes: user, workspace, agent, agent_capability, agent_task, agent_collaboration, workflow, audit_log, payment, sales, market, conversation, analytics, base.
- `backend/tests/`: vacío (sin pruebas automatizadas).
- `backend/migrations/`: vacío.
- Dependencias instaladas: fastapi, sqlalchemy, uvicorn, pydantic-settings, passlib, python-jose, aiosqlite.
- `httpx`: NO instalado (necesario para cliente Ollama).
- `pytest`: NO instalado.

### Frontend
- Vite + React + TypeScript.
- `src/services/apiClient.ts`: cliente axios con modo mock.
- `src/services/mockData.ts`: datos simulados (dashboard, productos, nichos, etc.).
- Páginas: Dashboard, Products, MarketIntelligence (todas leen `mockData`, no backend real).
- `VITE_USE_MOCK_DATA=false` en `.env`, pero páginas ignoran `apiClient` y leen `mockData` directamente (incoherencia).
- Build de Vite: exitoso (`dist/`).
- `tsc -b`: errores de tipos preexistentes en charts, DataTable, DetailDrawer, hooks, MainLayout, Dashboard, mockData.

### Inteligencia artificial / Ollama
- `config.py`: `OLLAMA_BASE_URL=http://localhost:11434`, `OLLAMA_DEFAULT_MODEL=qwen3.5:4b`.
- No hay cliente HTTP a Ollama.
- No hay agente ejecutable verificado.
- Ollama no verificado como servicio en ejecución.

### Automatización
- Modelos de workflow y agente definidos.
- Sin motor de ejecución, sin reintentos, sin recuperación.
- Sin aprobaciones funcionales.

### Integraciones externas
- WhatsApp, Pey/CoDi, redes afiliadas: sin adaptadores, sin credenciales verificadas.
- No marcar como activas.

## 2. Problemas confirmados

| # | Problema | Evidencia | Impacto |
|---|----------|-----------|---------|
| 1 | Routers no montados | `router.py` solo health + products | Agentes/workflows/webhooks/pagos devuelven 404 |
| 2 | Auth fallback inseguro | `auth.py` `get_current_user` retorna DEMO_USER_CONTEXT sin token | Acceso sin autenticar posible |
| 3 | Products hardcodeados | `products.py` lista estática de 3 productos | No persiste ni consume BD |
| 4 | Frontend usa mockData | Páginas leen `mockData.ts`, no `apiClient` | No hay conexión real frontend-backend |
| 5 | Incoherencia VITE_USE_MOCK_DATA | `.env` dice false, código ignora apiClient | Modo mock no controlable |
| 6 | Sin pruebas | `backend/tests/` vacío | Sin cobertura automatizada |
| 7 | httpx no instalado | `python -c "import httpx"` falla | No se puede construir cliente Ollama |
| 8 | pytest no instalado | No hay runner de pruebas | No se puede ejecutar Phase B |
| 9 | tsc -b errores preexistentes | charts, DataTable, DetailDrawer, hooks, MainLayout, Dashboard, mockData | Build de tipos falla |

## 3. Archivos involucrados (para modificar o crear)

Backend a crear:
- `backend/app/services/ollama.py`
- `backend/app/services/agent_service.py`
- `backend/app/services/workflow_service.py`
- `backend/app/services/approval_service.py`
- `backend/app/services/webhook_service.py`
- `backend/app/api/v1/endpoints/ollama.py` (nuevo)
- `backend/tests/conftest.py`
- `backend/tests/test_*.py`

Backend a modificar:
- `backend/app/api/v1/router.py` (montar routers)
- `backend/app/api/v1/endpoints/auth.py` (corregir get_current_user)
- `backend/app/api/v1/endpoints/products.py` (conectar a BD/real)
- `backend/app/main.py` (observabilidad/health Ollama si procede)

Frontend a modificar:
- `src/services/apiClient.ts`
- `src/pages/Dashboard.tsx` (health/productos reales + indica origen)
- `src/pages/Products.tsx` (productos reales + indica origen)
- `.env` NO se sobrescribe (regla).

Documentación a crear (Phase 20):
- `docs/ENTREGABLES/NEXUS-004.1/ESTADO_INICIAL.md`
- `docs/ENTREGABLES/NEXUS-004.1/PLAN_IMPLEMENTACION.md`
- `docs/ENTREGABLES/NEXUS-004.1/PRUEBAS.md`
- `docs/ENTREGABLES/NEXUS-004.1/ESTADO_OLLAMA.md`
- `docs/ENTREGABLES/NEXUS-004.1/ESTADO_AGENTES.md`
- `docs/ENTREGABLES/NEXUS-004.1/ESTADO_WORKFLOWS.md`
- `docs/ENTREGABLES/NEXUS-004.1/ESTADO_SEGURIDAD.md`
- `docs/ENTREGABLES/NEXUS-004.1/CHECKPOINT.md`
- `docs/ENTREGABLES/NEXUS-004.1/INFORME_FINAL.md`

## 4. Dependencias

Instaladas ya: fastapi, sqlalchemy, uvicorn, pydantic-settings, passlib, python-jose, aiosqlite.
A instalar (dev, local): pytest, pytest-asyncio, httpx.
No se añaden servicios de pago ni se depende de Codex.

## 5. Riesgos

- Auth fallback a usuario demo puede exponer endpoints si no se corrige.
- Ollama puede no estar disponible en el entorno (degradado, no operativo).
- tsc -b errores preexistentes pueden bloquear `npm run build` (que usa tsc -b).
- No declarar integraciones externas como activas sin autenticación y prueba.

## 6. Plan de ejecución (bloques)

1. Fase A: checkpoint y estado inicial (este documento).
2. Fase B: instalar pytest/httpx, crear tests aislados (health, db, products, auth).
3. Fase C: corregir errores TypeScript localizados; ejecutar tsc -b y vite build.
4. Fase D: conectar health y productos al backend real desde el frontend; modo mock coherente.
5. Fase E: autenticación y autorización (registro, login, JWT, roles, aislamiento por organización).
6. Fase F: cliente Ollama (estado, modelos, envío de tarea, timeouts).
7. Fase G: delegación controlada (Nemotron via PI para planificación; Qwen local vía Ollama para tareas).
8. Fase H: 3 agentes funcionales (research, product analysis, analytics).
9. Fase I: motor de workflows (estados, ejecución, reintentos, recuperación).
10. Fase J: aprobaciones humanas (crear, consultar, aprobar, rechazar, historial).
11. Fase K: infraestructura genérica de webhooks (registro, idempotencia, reintentos).
12. Fase L: montar routers con servicios y pruebas.
13. Fase M: observabilidad (logs, health de Ollama, IDs de correlación).
14. Documentación y informe final.

Checkpoint: `docs/ENTREGABLES/NEXUS-004.1/CHECKPOINT.md` (se actualiza tras cada bloque).

---
Estado de NEXUS-004.1 al iniciar: EN EJECUCIÓN (Fase A completada).
