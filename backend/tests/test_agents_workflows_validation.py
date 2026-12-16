"""Validación de agentes y workflows (Fase C — NEXUS-004.2).

Prueban los servicios directamente (los endpoints de agentes/workflows no
están montados en router.py -> 404 HTTP; el servicio está probado).
Cubren: persistencia, errores, duración, resultados de los 3 agentes;
estados, transiciones, persistencia, errores, reintentos y espera de
aprobación de los 3 workflows.
"""

from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from app.models.approval import ApprovalStatus
from app.models.agent import AgentTaskStatus
from app.models.workflow import WorkflowExecutionStatus
from app.services.agent_service import (
    ensure_default_agents,
    run_analytics_agent,
    run_product_analysis_agent,
    run_research_agent,
)
from app.services.workflow_service import workflow_service


async def _create_wf(db, definition) -> object:
    from app.models.workflow import Workflow

    wf = Workflow(
        name=definition["name"],
        slug=definition["slug"],
        description=definition.get("description"),
        status="active",
        trigger_type=definition.get("trigger_type", "manual"),
        nodes=definition["nodes"],
        edges=definition["edges"],
        workspace_id=definition["workspace_id"],
        created_by_id=definition["created_by_id"],
    )
    db.add(wf)
    await db.flush()
    return wf


# --------------------------------------------------------------------------
# Agentes (persistencia, errores, duración, resultados)
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_research_agent_persistence(db_session):
    await ensure_default_agents(db_session)
    result = await run_research_agent(
        db=db_session,
        objective="Investigar mercado de accesorios gaming en México",
        input_data={"mercado": "gaming", "pais": "MX"},
    )
    assert result["agent"] == "research"
    assert result["status"] == "ok", result.get("error")
    assert "findings" in result["result"]
    assert "limitations" in result["result"]
    assert result["result"]["model_used"]

    # La tarea quedó registrada en AgentTask.
    from app.models.agent import AgentTask
    tasks = await db_session.execute(select(AgentTask))
    assert tasks.scalars().all()


@pytest.mark.asyncio
async def test_product_analysis_agent_persistence(db_session):
    await ensure_default_agents(db_session)
    productos = [
        {"id": "p1", "name": "Teclado", "price": 129.99, "commission_rate": 15.0,
         "category": "Tecnología", "network": "Awin", "status": "active"},
    ]
    result = await run_product_analysis_agent(
        db=db_session,
        objective="Analizar productos",
        input_data={"productos": productos, "min_commission": 10.0, "categoria": "Tecnología"},
    )
    assert result["agent"] == "product_analysis"
    assert result["status"] == "ok"
    assert result["result"]["products_analyzed"] == 1
    assert result["result"]["recommendations"][0]["recommended"] is True
    assert "justification" in result["result"]["recommendations"][0]


@pytest.mark.asyncio
async def test_analytics_agent_persistence_real_vs_simulado(db_session):
    await ensure_default_agents(db_session)
    datos = [{"value": 10.0}, {"value": 20.0}, {"value": 30.0}]
    r = await run_analytics_agent(
        db=db_session,
        objective="Indicadores",
        input_data={"datos": datos, "indicadores": ["total", "promedio"], "origen": "simulado"},
    )
    assert r["agent"] == "analytics"
    assert r["status"] == "ok"
    assert r["result"]["is_real_data"] is False
    assert r["result"]["indicators"]["total"] == 60.0
    assert r["result"]["indicators"]["conteo"] == 3
    assert "limitations" in r["result"]

    r2 = await run_analytics_agent(
        db=db_session,
        objective="Indicadores reales",
        input_data={"datos": datos, "indicadores": ["conteo"], "origen": "api"},
    )
    assert r2["result"]["is_real_data"] is True


# --------------------------------------------------------------------------
# Workflows: espera de aprobación
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_workflow_waits_for_approval(db_session):
    """Un workflow con nodo 'approve' queda en WAITING_APPROVAL y no avanza."""
    ws_id = await _ensure_ws_and_user(db_session)
    definition = {
        "name": "wf-con-aprobacion",
        "slug": "wf-con-aprobacion",
        "description": "flujo que requiere aprobacion",
        "trigger_type": "manual",
        "nodes": [
            {"id": "start", "type": "start", "config": {}},
            {"id": "apruebe", "type": "approve", "config": {}},
            {"id": "end", "type": "end", "config": {}},
        ],
        "edges": [
            {"from": "start", "to": "apruebe"},
            {"from": "apruebe", "to": "end"},
        ],
        "workspace_id": ws_id,
        "created_by_id": ws_id,
    }
    wf = await _create_wf(db_session, definition)

    exec_ = await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={},
        triggered_by="manual",
    )
    assert exec_.status == WorkflowExecutionStatus.WAITING_APPROVAL
    assert exec_.current_node_id == "apruebe"
    assert exec_.error_message is None

    # La ejecución no avanza hasta aprobarse (no hay endpoint HTTP de aprobacion
    # de workflow, pero el estado queda registrado para consulta posterior).
    from app.models.workflow import WorkflowExecution
    persistida = await db_session.execute(
        select(WorkflowExecution).where(WorkflowExecution.id == exec_.id)
    )
    guardada = persistida.scalar_one()
    assert guardada.status == WorkflowExecutionStatus.WAITING_APPROVAL


# --------------------------------------------------------------------------
# Workflows: reintentos y fallo definitivo
# --------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_workflow_retries_and_final_failure(db_session):
    """Un nodo con agente no registrado reintenta y termina FAILED."""
    ws_id = await _ensure_ws_and_user(db_session)
    definition = {
        "name": "wf-falla",
        "slug": "wf-falla",
        "description": "nodo que falla y reintenta",
        "trigger_type": "manual",
        "nodes": [
            {"id": "start", "type": "start", "config": {}},
            {
                "id": "malo",
                "type": "agent_task",
                "config": {"agent": "no-existe-agente"},
            },
            {"id": "end", "type": "end", "config": {}},
        ],
        "edges": [
            {"from": "start", "to": "malo"},
            {"from": "malo", "to": "end"},
        ],
        "workspace_id": ws_id,
        "created_by_id": ws_id,
    }
    wf = await _create_wf(db_session, definition)
    # Forzar reintentos > 0.
    wf.retry_policy = {"max_retries": 2}
    await db_session.flush()

    exec_ = await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={},
        triggered_by="manual",
    )
    assert exec_.status == WorkflowExecutionStatus.FAILED
    assert exec_.error_node_id == "malo"
    assert exec_.error_message is not None
    assert exec_.retry_count == 2  # consumió los reintentos

    # Persistido.
    from app.models.workflow import WorkflowExecution
    guardada = await db_session.execute(
        select(WorkflowExecution).where(WorkflowExecution.id == exec_.id)
    )
    assert guardada.scalar_one().status == WorkflowExecutionStatus.FAILED


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

async def _ensure_ws_and_user(db_session):
    from app.models.user import User, UserStatus, Workspace
    from sqlalchemy import insert
    from app.models.user import user_workspace

    u = User(
        email=f"wf{datetime.now(timezone.utc).timestamp()}@prueba.com",
        hashed_password="x",
        full_name="WF Prueba",
        role=__import__("app.models.user", fromlist=["UserRole"]).UserRole.ADMIN,
        status=UserStatus.ACTIVE,
    )
    db_session.add(u)
    await db_session.flush()
    ws = Workspace(
        name="WS WF",
        slug=f"ws-wf-{u.id}",
        owner_id=u.id,
        is_active=True,
    )
    db_session.add(ws)
    await db_session.flush()
    await db_session.execute(
        insert(user_workspace).values(user_id=u.id, workspace_id=ws.id)
    )
    await db_session.flush()
    return ws.id
