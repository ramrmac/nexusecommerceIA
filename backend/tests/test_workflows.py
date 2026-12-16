"""Pruebas del motor de workflows (Phase I)."""

import uuid

import pytest
from sqlalchemy import select

from app.models.workflow import Workflow, WorkflowExecution, WorkflowExecutionStatus
from app.services.agent_service import _ensure_default_workspace_and_user
from app.services.workflow_service import (
    workflow_service,
)


async def _create_workflow(db, definition) -> Workflow:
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


@pytest.mark.asyncio
async def test_product_analysis_workflow_completes(db_session):
    workspace_id = await _ensure_default_workspace_and_user(db_session)
    definition = workflow_service.build_product_analysis_workflow(
        workspace_id=workspace_id, created_by_id=workspace_id
    )
    wf = await _create_workflow(db_session, definition)

    result = await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={
            "productos": [
                {"id": "p1", "name": "Teclado", "price": 129.99, "commission_rate": 15.0,
                 "category": "Tecnología", "network": "Awin", "status": "active"},
            ],
            "min_commission": 10.0,
            "categoria": "Tecnología",
        },
    )
    assert result.status == WorkflowExecutionStatus.COMPLETED
    assert result.output_data is not None
    assert "results" in result.output_data
    assert result.duration_ms >= 0


@pytest.mark.asyncio
async def test_report_workflow_completes(db_session):
    workspace_id = await _ensure_default_workspace_and_user(db_session)
    definition = workflow_service.build_report_workflow(
        workspace_id=workspace_id, created_by_id=workspace_id
    )
    wf = await _create_workflow(db_session, definition)

    result = await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={
            "datos": [{"value": 10.0}, {"value": 20.0}, {"value": 30.0}],
            "indicadores": ["total", "promedio"],
            "origen": "simulado",
        },
    )
    assert result.status == WorkflowExecutionStatus.COMPLETED
    assert result.output_data["results"]["analytics"]["output"]["indicators"]["conteo"] == 3


@pytest.mark.asyncio
async def test_workflow_persists_execution(db_session):
    workspace_id = await _ensure_default_workspace_and_user(db_session)
    definition = workflow_service.build_report_workflow(
        workspace_id=workspace_id, created_by_id=workspace_id
    )
    wf = await _create_workflow(db_session, definition)

    await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={"datos": [{"value": 5.0}], "indicadores": ["conteo"], "origen": "simulado"},
    )

    executions = await db_session.execute(
        select(WorkflowExecution).where(WorkflowExecution.workflow_id == wf.id)
    )
    found = executions.scalars().all()
    assert len(found) == 1
    assert found[0].status == WorkflowExecutionStatus.COMPLETED


@pytest.mark.asyncio
async def test_workflow_unknown_agent_fails(db_session):
    workspace_id = await _ensure_default_workspace_and_user(db_session)
    bad_definition = {
        "name": "wf-agente-desconocido",
        "slug": "wf-agente-desconocido",
        "description": "agente no existe",
        "trigger_type": "manual",
        "nodes": [
            {"id": "start", "type": "start", "config": {}},
            {
                "id": "bad",
                "type": "agent_task",
                "config": {"agent": "no-existe-agente"},
            },
            {"id": "end", "type": "end", "config": {}},
        ],
        "edges": [
            {"from": "start", "to": "bad"},
            {"from": "bad", "to": "end"},
        ],
        "workspace_id": workspace_id,
        "created_by_id": workspace_id,
    }
    wf = await _create_workflow(db_session, bad_definition)

    result = await workflow_service.execute(
        db=db_session,
        workflow=wf,
        input_data={},
    )
    assert result.status == WorkflowExecutionStatus.FAILED
    assert result.error_node_id == "bad"
    assert result.error_message is not None
