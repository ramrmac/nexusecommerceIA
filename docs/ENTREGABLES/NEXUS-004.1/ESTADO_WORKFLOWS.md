# Estado de Workflows — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1  
**Estado:** MOTOR EJECUTABLE (3 workflows definidos y probados)

## Modelo reutilizado

Se usaron los modelos existentes `Workflow` y `WorkflowExecution` (definición con nodos/aristas en JSON, estados, reintentos, ejecución, registro de resultados y errores). Se añadió el estado `WAITING_APPROVAL` a `WorkflowExecutionStatus`.

## Estados de ejecución

- PENDING, RUNNING, WAITING_APPROVAL, COMPLETED, FAILED, CANCELLED.

## Capacidad del motor

- Definición de procesos con nodos y aristas.
- Ejecución paso a paso respetando dependencias (grafo de adyacencia desde `edges`).
- Registro de resultados y errores por nodo (`node_executions`).
- Reintentos limitados (`max_retries`).
- Cancelación controlada (bandera de cancelación).
- Espera de aprobación humana (`WAITING_APPROVAL`): una ejecución se detiene en este estado a la espera de aprobación externa.
- No permite ejecución arbitraria de código. Acciones cerradas: `agent_task`, `transform`, `notify`, `approve`, `condition`.
- Las acciones financieras o de envío externo requieren aprobación (quedan en `WAITING_APPROVAL`).

## Workflows locales y seguros (plantillas)

1. **Investigación comercial** (`wf-investigacion-comercial`): start → agent_task (research-agent) → end.
2. **Análisis de productos** (`wf-analisis-productos`): start → agent_task (product-analysis-agent) → end.
3. **Generación de informe** (`wf-generacion-informe`): start → agent_task (analytics-agent) → end.

Cada plantilla define nodos, aristas, workspace y creador.

## Registro

Cada ejecución se registra como `WorkflowExecution` con: workflow, input_data, output_data, estado, nodo actual, mensaje de error, nodo de error, reintentos, tiempos (started_at, completed_at, duration_ms), node_executions, trigger.

## Pruebas

`backend/tests/test_workflows.py`:

- `test_product_analysis_workflow_completes`: ejecución hasta COMPLETED con resultados.
- `test_report_workflow_completes`: ejecución del workflow de informe; indicadores correctos.
- `test_workflow_persists_execution`: la ejecución se persiste y se recupera por `workflow_id`.
- `test_workflow_unknown_agent_fails`: flujo con agente no registrado termina en FAILED con `error_node_id` y `error_message`.

## Limitaciones

- Los endpoints de workflows (`/api/v1/workflows/*`) siguen sin montarse en `router.py`; la ejecución se realiza por servicio directo (`workflow_service.execute`).
- No se implementó ejecución arbitraria de código ni operaciones financieras/envíos externos sin aprobación.
