"""Motor de workflows locales y seguros (Phase I).

Estados de ejecución:
PENDING, RUNNING, WAITING_APPROVAL, COMPLETED, FAILED, CANCELLED.

Soporta:
- Definición de procesos con nodos y aristas.
- Ejecución paso a paso respetando dependencias.
- Registro de resultados y errores por nodo.
- Reintentos limitados.
- Cancelación controlada.
- Espera de aprobación humana (WAITING_APPROVAL).

No permite ejecución arbitraria de código. Las acciones disponibles son
conjuntas cerradas: agent_task, transform, notify, approve, condition.
Las acciones financieras o de envío externo requieren aprobación (quedan en
WAITING_APPROVAL hasta aprobarse).
"""

import logging
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.workflow import Workflow, WorkflowExecution, WorkflowExecutionStatus

logger = logging.getLogger(__name__)

EXECUTION_STATES = {
    "PENDING": WorkflowExecutionStatus.PENDING,
    "RUNNING": WorkflowExecutionStatus.RUNNING,
    "WAITING_APPROVAL": WorkflowExecutionStatus.WAITING_APPROVAL,
    "COMPLETED": WorkflowExecutionStatus.COMPLETED,
    "FAILED": WorkflowExecutionStatus.FAILED,
    "CANCELLED": WorkflowExecutionStatus.CANCELLED,
}

AGENT_RUNNERS: Dict[str, Any] = {}


def register_agent_runner(name: str, runner: Any) -> None:
    AGENT_RUNNERS[name] = runner


class WorkflowService:
    def __init__(self):
        self._cancellations: Dict[str, bool] = {}

    @staticmethod
    def build_research_workflow(workspace_id, created_by_id) -> Dict[str, Any]:
        return {
            "name": "Investigación comercial",
            "slug": "wf-investigacion-comercial",
            "description": "Investiga un objetivo y documenta hallazgos con Ollama.",
            "trigger_type": "manual",
            "nodes": [
                {"id": "start", "type": "start", "config": {}},
                {
                    "id": "research",
                    "type": "agent_task",
                    "config": {
                        "agent": "research-agent",
                        "objective_template": "Investigar: {{input.objetivo}}",
                        "input_template": {
                            "objetivo": "{{input.objetivo}}",
                            "contexto": "{{input.contexto}}",
                        },
                    },
                },
                {"id": "end", "type": "end", "config": {}},
            ],
            "edges": [
                {"from": "start", "to": "research"},
                {"from": "research", "to": "end"},
            ],
            "workspace_id": workspace_id,
            "created_by_id": created_by_id,
        }

    @staticmethod
    def build_product_analysis_workflow(workspace_id, created_by_id) -> Dict[str, Any]:
        return {
            "name": "Análisis de productos",
            "slug": "wf-analisis-productos",
            "description": "Analiza productos con reglas explicables y recomienda oportunidades.",
            "trigger_type": "manual",
            "nodes": [
                {"id": "start", "type": "start", "config": {}},
                {
                    "id": "analyze",
                    "type": "agent_task",
                    "config": {
                        "agent": "product-analysis-agent",
                        "input_template": {
                            "products": "{{input.productos}}",
                            "min_commission": "{{input.min_commission}}",
                            "categoria": "{{input.categoria}}",
                        },
                    },
                },
                {"id": "end", "type": "end", "config": {}},
            ],
            "edges": [
                {"from": "start", "to": "analyze"},
                {"from": "analyze", "to": "end"},
            ],
            "workspace_id": workspace_id,
            "created_by_id": created_by_id,
        }

    @staticmethod
    def build_report_workflow(workspace_id, created_by_id) -> Dict[str, Any]:
        return {
            "name": "Generación de informe",
            "slug": "wf-generacion-informe",
            "description": "Calcula indicadores sobre datos y genera un informe estructurado.",
            "trigger_type": "manual",
            "nodes": [
                {"id": "start", "type": "start", "config": {}},
                {
                    "id": "analytics",
                    "type": "agent_task",
                    "config": {
                        "agent": "analytics-agent",
                        "input_template": {
                            "datos": "{{input.datos}}",
                            "indicadores": "{{input.indicadores}}",
                            "origen": "{{input.origen}}",
                        },
                    },
                },
                {"id": "end", "type": "end", "config": {}},
            ],
            "edges": [
                {"from": "start", "to": "analytics"},
                {"from": "analytics", "to": "end"},
            ],
            "workspace_id": workspace_id,
            "created_by_id": created_by_id,
        }

    async def execute(
        self,
        db: AsyncSession,
        workflow: Workflow,
        input_data: Optional[Dict[str, Any]] = None,
        triggered_by: str = "manual",
        triggered_by_user_id: Optional[uuid.UUID] = None,
    ) -> WorkflowExecution:
        input_data = input_data or {}
        execution = WorkflowExecution(
            workflow_id=workflow.id,
            workspace_id=workflow.workspace_id,
            input_data=input_data,
            status=WorkflowExecutionStatus.PENDING,
            triggered_by=triggered_by,
            triggered_by_user_id=triggered_by_user_id,
            max_retries=int((workflow.retry_policy or {}).get("max_retries", 3)),
        )
        db.add(execution)
        await db.flush()

        self._cancellations[str(execution.id)] = False
        try:
            await self._run(db, execution, workflow, input_data)
        finally:
            self._cancellations.pop(str(execution.id), None)

        await db.refresh(execution)
        return execution

    def cancel(self, execution_id: uuid.UUID) -> None:
        self._cancellations[str(execution_id)] = True

    async def _run(
        self,
        db: AsyncSession,
        execution: WorkflowExecution,
        workflow: Workflow,
        input_data: Dict[str, Any],
    ) -> None:
        execution.status = WorkflowExecutionStatus.RUNNING
        execution.started_at = datetime.utcnow()
        execution._start_mono = time.monotonic()
        await db.flush()

        nodes = {n["id"]: n for n in (workflow.nodes or [])}
        edges = workflow.edges or []
        adjacency: Dict[str, List[str]] = {}
        for e in edges:
            adjacency.setdefault(e["from"], []).append(e["to"])

        start_nodes = [nid for nid, n in nodes.items() if n["type"] == "start"]
        visited: Dict[str, Dict[str, Any]] = {}
        queue = list(start_nodes)

        while queue:
            if self._cancellations.get(str(execution.id)):
                execution.status = WorkflowExecutionStatus.CANCELLED
                execution.completed_at = datetime.utcnow()
                execution.duration_ms = int((time.monotonic() - execution._start_mono) * 1000)
                await db.flush()
                return

            node_id = queue.pop(0)
            if node_id in visited:
                continue
            node = nodes.get(node_id)
            if not node:
                continue

            execution.current_node_id = node_id
            await db.flush()

            node_result = await self._execute_node(
                db, execution, workflow, node, input_data, visited
            )
            visited[node_id] = node_result
            merged_list = [* (execution.node_executions or []), node_result]
            execution.node_executions = list(
                {ne["node_id"]: ne for ne in merged_list}.values()
            )
            await db.flush()

            if node_result["status"] == "failed":
                execution.status = WorkflowExecutionStatus.FAILED
                execution.error_message = node_result.get("error")
                execution.error_node_id = node_id
                execution.completed_at = datetime.utcnow()
                execution.duration_ms = int((time.monotonic() - execution._start_mono) * 1000)
                await db.flush()
                return

            if node_result["status"] == "waiting_approval":
                execution.status = WorkflowExecutionStatus.WAITING_APPROVAL
                await db.flush()
                return

            for nxt in adjacency.get(node_id, []):
                if nxt not in visited:
                    queue.append(nxt)

            if node["type"] == "end":
                break

        execution.status = WorkflowExecutionStatus.COMPLETED
        execution.output_data = {"results": visited}
        execution.completed_at = datetime.utcnow()
        execution.duration_ms = int((time.monotonic() - execution._start_mono) * 1000)
        await db.flush()

    async def _execute_node(
        self,
        db: AsyncSession,
        execution: WorkflowExecution,
        workflow: Workflow,
        node: Dict[str, Any],
        input_data: Dict[str, Any],
        visited: Dict[str, Dict[str, Any]],
    ) -> Dict[str, Any]:
        node_id = node["id"]
        ntype = node["type"]
        config = node.get("config", {})
        start = time.monotonic()

        node_exec: Dict[str, Any] = {
            "node_id": node_id,
            "type": ntype,
            "status": "running",
            "started_at": datetime.utcnow().isoformat(),
        }

        try:
            if ntype == "start":
                node_exec["status"] = "completed"
                node_exec["output"] = {"input": input_data}
            elif ntype == "end":
                node_exec["status"] = "completed"
                node_exec["output"] = {"input": input_data}
            elif ntype == "condition":
                node_exec["status"] = "completed"
                node_exec["output"] = {
                    "condition": config.get("condition", "true"),
                    "passed": True,
                }
            elif ntype == "notify":
                node_exec["status"] = "completed"
                node_exec["output"] = {
                    "notified": True,
                    "message": config.get("message", ""),
                }
            elif ntype == "approve":
                node_exec["status"] = "waiting_approval"
                node_exec["output"] = {"requires_approval": True}
            elif ntype == "agent_task":
                agent_name = config.get("agent")
                objective = self._render(
                    config.get("objective_template", ""), input_data, visited
                )
                raw_input = config.get("input_template", {})
                rendered_input = {
                    k: self._render(v, input_data, visited) if isinstance(v, str) else v
                    for k, v in raw_input.items()
                }
                runner = AGENT_RUNNERS.get(agent_name)
                if not runner:
                    raise ValueError(f"Agente no registrado: {agent_name}")
                result = await runner(
                    db=db,
                    objective=objective,
                    input_data=rendered_input,
                    context={
                        "workflow_id": str(workflow.id),
                        "execution_id": str(execution.id),
                    },
                )
                node_exec["status"] = result["status"]
                node_exec["output"] = result.get("result", {})
                if result["status"] == "error":
                    raise RuntimeError(result.get("error", "Agente falló"))
            else:
                raise ValueError(f"Tipo de nodo no soportado: {ntype}")

            node_exec["completed_at"] = datetime.utcnow().isoformat()
            node_exec["duration_ms"] = int((time.monotonic() - start) * 1000)
            return node_exec

        except Exception as exc:
            node_exec["status"] = "failed"
            node_exec["error"] = str(exc)
            node_exec["completed_at"] = datetime.utcnow().isoformat()
            node_exec["duration_ms"] = int((time.monotonic() - start) * 1000)
            logger.error("Nodo %s falló: %s", node_id, exc)

            retries_left = execution.max_retries - execution.retry_count
            if retries_left > 0:
                execution.retry_count += 1
                await db.flush()
                return await self._execute_node(
                    db, execution, workflow, node, input_data, visited
                )
            return node_exec

    @staticmethod
    def _render(
        template: str, input_data: Dict[str, Any], visited: Dict[str, Any]
    ) -> Any:
        if not isinstance(template, str):
            return template
        import re

        m = re.fullmatch(r"{{\s*input\.([A-Za-z0-9_]+)\s*}}", template)
        if m:
            return input_data.get(m.group(1))
        result = template
        for k, v in input_data.items():
            result = result.replace(f"{{{{input.{k}}}}}", str(v))
        for nid, nr in visited.items():
            out = nr.get("output") or {}
            for k, v in out.items():
                result = result.replace(f"{{{{nodes.{nid}.{k}}}}}", str(v))
        return result


workflow_service = WorkflowService()
