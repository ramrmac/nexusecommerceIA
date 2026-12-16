# Validación de Agentes y Workflows — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2 — Fase C — Validación de agentes y workflows

## 1. Método

Se prueban los servicios directamente (los endpoints de agentes/workflows no están montados en router.py → 404 HTTP; el servicio está probado). Base de datos aislada en SQLite en memoria.

Archivo: `backend/tests/test_agents_workflows_validation.py`

## 2. Agentes (3 funcionales)

| Agente | Prueba | Estatus | Verifica |
|--------|--------|---------|----------|
| Research | test_research_agent_persistence | PASSED | Ejecuta contra Ollama, devuelve findings/limitations/modelo, registra AgentTask |
| Product Analysis | test_product_analysis_agent_persistence | PASSED | Reglas explicables, puntuación, justificación, no inventa comisiones |
| Analytics | test_analytics_agent_persistence_real_vs_simulado | PASSED | Distingue datos reales de simulados, indicadores (total/promedio/conteo) |

Cada ejecución registra AgentTask: id, tipo, estado, tarea, modelo, resultado, errores, fecha, duración.

## 3. Workflows (3 plantillas + validaciones)

### Workflow de espera de aprobación

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_workflow_waits_for_approval | PASSED | Nodo `approve` deja el workflow en WAITING_APPROVAL; no avanza sin aprobación; persistido |

### Workflow con reintentos y fallo

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_workflow_retries_and_final_failure | PASSED | Agente no registrado → reintenta (max_retries=2) → FAILED con error_node_id y error_message; persistido |

### Workflows básicos (NEXUS-004.1, test_workflows.py)

| Prueba | Estatus |
|--------|---------|
| test_product_analysis_workflow_completes | PASSED |
| test_report_workflow_completes | PASSED |
| test_workflow_persists_execution | PASSED |
| test_workflow_unknown_agent_fails | PASSED |

## 4. Tareas que necesitan aprobación

- Un workflow con nodo `approve` queda en `WAITING_APPROVAL` y no avanza hasta aprobarse.
- El endpoint de aprobación de tareas de agente requiere rol admin/manager y no permite auto-aprobación.
- No se completa una tarea con requisito de aprobación sin la aprobación explícita.

## 5. Resultados de Ollama validados

- `validate_output` verifica que status sea "ok", respuesta no vacía y (si se pide) JSON válido antes de usar el resultado.
- Las delegaciones registran modelo, duración, estado, error y validación.

## 6. Limitaciones

- Endpoints HTTP de agentes/workflows no montados (404). Se validan los servicios directamente.
- Research Agent depende de Ollama; si Ollama no está disponible, la tarea falla con estado `error`.
