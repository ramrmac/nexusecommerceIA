"""Workflows and Automation endpoints."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.workflow import (
    Workflow,
    WorkflowStatus,
    WorkflowTriggerType,
    WorkflowNodeType,
    WorkflowExecution,
    WorkflowExecutionStatus,
)
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


# Workflow Schemas
class WorkflowCreate(BaseModel):
    name: str
    description: str | None = None
    trigger_type: WorkflowTriggerType = WorkflowTriggerType.MANUAL
    trigger_config: dict = {}
    nodes: List[dict] = []
    edges: List[dict] = []
    variables: dict = {}
    max_concurrent_executions: int = 10
    timeout_seconds: int = 300
    retry_policy: dict = {}
    continue_on_error: bool = False


class WorkflowUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    trigger_type: WorkflowTriggerType | None = None
    trigger_config: dict | None = None
    nodes: List[dict] | None = None
    edges: List[dict] | None = None
    variables: dict | None = None
    max_concurrent_executions: int | None = None
    timeout_seconds: int | None = None
    retry_policy: dict | None = None
    continue_on_error: bool | None = None
    status: WorkflowStatus | None = None


class WorkflowResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    status: str
    trigger_type: str
    trigger_config: dict
    nodes: List[dict]
    edges: List[dict]
    variables: dict
    max_concurrent_executions: int
    timeout_seconds: int
    retry_policy: dict
    continue_on_error: bool
    version: int
    is_template: bool
    total_executions: int
    successful_executions: int
    failed_executions: int
    last_executed_at: str | None
    avg_execution_time_ms: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedWorkflows(BaseModel):
    items: List[WorkflowResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Workflow Execution Schemas
class WorkflowExecutionCreate(BaseModel):
    input_data: dict = {}
    variables: dict = {}
    context: dict = {}


class WorkflowExecutionResponse(BaseModel):
    id: str
    workflow_id: str
    input_data: dict
    output_data: dict | None
    variables: dict
    status: str
    current_node_id: str | None
    error_message: str | None
    error_node_id: str | None
    retry_count: int
    started_at: str | None
    completed_at: str | None
    duration_ms: int
    triggered_by: str
    trigger_payload: dict
    context: dict
    node_executions: List[dict]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedWorkflowExecutions(BaseModel):
    items: List[WorkflowExecutionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Workflow Endpoints
@router.get("", response_model=PaginatedWorkflows)
async def list_workflows(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: WorkflowStatus | None = Query(None),
    trigger_type: WorkflowTriggerType | None = Query(None),
    search: str | None = Query(None),
):
    """List workflows."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Workflow).where(Workflow.workspace_id == workspace_id)

    if status:
        query = query.where(Workflow.status == status)
    if trigger_type:
        query = query.where(Workflow.trigger_type == trigger_type)
    if search:
        query = query.where(Workflow.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Workflow.created_at.desc())
    result = await db.execute(query)
    workflows = result.scalars().all()

    return PaginatedWorkflows(
        items=[
            WorkflowResponse(
                id=str(w.id),
                name=w.name,
                slug=w.slug,
                description=w.description,
                status=w.status.value,
                trigger_type=w.trigger_type.value,
                trigger_config=w.trigger_config,
                nodes=w.nodes,
                edges=w.edges,
                variables=w.variables,
                max_concurrent_executions=w.max_concurrent_executions,
                timeout_seconds=w.timeout_seconds,
                retry_policy=w.retry_policy,
                continue_on_error=w.continue_on_error,
                version=w.version,
                is_template=w.is_template,
                total_executions=w.total_executions,
                successful_executions=w.successful_executions,
                failed_executions=w.failed_executions,
                last_executed_at=w.last_executed_at.isoformat() if w.last_executed_at else None,
                avg_execution_time_ms=w.avg_execution_time_ms,
                created_at=w.created_at.isoformat(),
                updated_at=w.updated_at.isoformat(),
            )
            for w in workflows
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
    workflow_data: WorkflowCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new workflow."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    import re
    slug = re.sub(r'[^a-z0-9]+', '-', workflow_data.name.lower()).strip('-')
    base_slug = slug
    counter = 1
    while True:
        result = await db.execute(
            select(Workflow).where(
                Workflow.slug == slug,
                Workflow.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    workflow = Workflow(
        **workflow_data.model_dump(),
        slug=slug,
        workspace_id=workspace_id,
        created_by_id=current_user.id,
    )
    db.add(workflow)
    await db.commit()
    await db.refresh(workflow)

    return WorkflowResponse(
        id=str(workflow.id),
        name=workflow.name,
        slug=workflow.slug,
        description=workflow.description,
        status=workflow.status.value,
        trigger_type=workflow.trigger_type.value,
        trigger_config=workflow.trigger_config,
        nodes=workflow.nodes,
        edges=workflow.edges,
        variables=workflow.variables,
        max_concurrent_executions=workflow.max_concurrent_executions,
        timeout_seconds=workflow.timeout_seconds,
        retry_policy=workflow.retry_policy,
        continue_on_error=workflow.continue_on_error,
        version=workflow.version,
        is_template=workflow.is_template,
        total_executions=workflow.total_executions,
        successful_executions=workflow.successful_executions,
        failed_executions=workflow.failed_executions,
        last_executed_at=workflow.last_executed_at.isoformat() if workflow.last_executed_at else None,
        avg_execution_time_ms=workflow.avg_execution_time_ms,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific workflow."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == UUID(workflow_id),
            Workflow.workspace_id == workspace_id
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    return WorkflowResponse(
        id=str(workflow.id),
        name=workflow.name,
        slug=workflow.slug,
        description=workflow.description,
        status=workflow.status.value,
        trigger_type=workflow.trigger_type.value,
        trigger_config=workflow.trigger_config,
        nodes=workflow.nodes,
        edges=workflow.edges,
        variables=workflow.variables,
        max_concurrent_executions=workflow.max_concurrent_executions,
        timeout_seconds=workflow.timeout_seconds,
        retry_policy=workflow.retry_policy,
        continue_on_error=workflow.continue_on_error,
        version=workflow.version,
        is_template=workflow.is_template,
        total_executions=workflow.total_executions,
        successful_executions=workflow.successful_executions,
        failed_executions=workflow.failed_executions,
        last_executed_at=workflow.last_executed_at.isoformat() if workflow.last_executed_at else None,
        avg_execution_time_ms=workflow.avg_execution_time_ms,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.patch("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: str,
    workflow_data: WorkflowUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a workflow."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == UUID(workflow_id),
            Workflow.workspace_id == workspace_id
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    update_data = workflow_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workflow, field, value)

    await db.commit()
    await db.refresh(workflow)

    return WorkflowResponse(
        id=str(workflow.id),
        name=workflow.name,
        slug=workflow.slug,
        description=workflow.description,
        status=workflow.status.value,
        trigger_type=workflow.trigger_type.value,
        trigger_config=workflow.trigger_config,
        nodes=workflow.nodes,
        edges=workflow.edges,
        variables=workflow.variables,
        max_concurrent_executions=workflow.max_concurrent_executions,
        timeout_seconds=workflow.timeout_seconds,
        retry_policy=workflow.retry_policy,
        continue_on_error=workflow.continue_on_error,
        version=workflow.version,
        is_template=workflow.is_template,
        total_executions=workflow.total_executions,
        successful_executions=workflow.successful_executions,
        failed_executions=workflow.failed_executions,
        last_executed_at=workflow.last_executed_at.isoformat() if workflow.last_executed_at else None,
        avg_execution_time_ms=workflow.avg_execution_time_ms,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat(),
    )


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a workflow."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == UUID(workflow_id),
            Workflow.workspace_id == workspace_id
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    await db.delete(workflow)
    await db.commit()


# Workflow Execution Endpoints
@router.post("/{workflow_id}/execute", response_model=WorkflowExecutionResponse, status_code=status.HTTP_201_CREATED)
async def execute_workflow(
    workflow_id: str,
    execution_data: WorkflowExecutionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Execute a workflow."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Workflow).where(
            Workflow.id == UUID(workflow_id),
            Workflow.workspace_id == workspace_id
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    if workflow.status != WorkflowStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Workflow is not active",
        )

    execution = WorkflowExecution(
        workflow_id=workflow.id,
        **execution_data.model_dump(),
        status=WorkflowExecutionStatus.PENDING,
        triggered_by="api",
        trigger_payload=execution_data.input_data,
        workspace_id=workspace_id,
        triggered_by_user_id=current_user.id,
    )
    db.add(execution)
    await db.commit()
    await db.refresh(execution)

    # TODO: Actually execute workflow (async task)
    # For now, just return the execution record

    return WorkflowExecutionResponse(
        id=str(execution.id),
        workflow_id=str(execution.workflow_id),
        input_data=execution.input_data,
        output_data=execution.output_data,
        variables=execution.variables,
        status=execution.status.value,
        current_node_id=execution.current_node_id,
        error_message=execution.error_message,
        error_node_id=execution.error_node_id,
        retry_count=execution.retry_count,
        started_at=execution.started_at.isoformat() if execution.started_at else None,
        completed_at=execution.completed_at.isoformat() if execution.completed_at else None,
        duration_ms=execution.duration_ms,
        triggered_by=execution.triggered_by,
        trigger_payload=execution.trigger_payload,
        context=execution.context,
        node_executions=execution.node_executions,
        created_at=execution.created_at.isoformat(),
        updated_at=execution.updated_at.isoformat(),
    )


@router.get("/{workflow_id}/executions", response_model=PaginatedWorkflowExecutions)
async def list_workflow_executions(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: WorkflowExecutionStatus | None = Query(None),
):
    """List executions for a workflow."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Workflow).where(
            Workflow.id == UUID(workflow_id),
            Workflow.workspace_id == workspace_id
        )
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )

    query = select(WorkflowExecution).where(WorkflowExecution.workflow_id == workflow.id)

    if status:
        query = query.where(WorkflowExecution.status == status)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(WorkflowExecution.created_at.desc())
    result = await db.execute(query)
    executions = result.scalars().all()

    return PaginatedWorkflowExecutions(
        items=[
            WorkflowExecutionResponse(
                id=str(e.id),
                workflow_id=str(e.workflow_id),
                input_data=e.input_data,
                output_data=e.output_data,
                variables=e.variables,
                status=e.status.value,
                current_node_id=e.current_node_id,
                error_message=e.error_message,
                error_node_id=e.error_node_id,
                retry_count=e.retry_count,
                started_at=e.started_at.isoformat() if e.started_at else None,
                completed_at=e.completed_at.isoformat() if e.completed_at else None,
                duration_ms=e.duration_ms,
                triggered_by=e.triggered_by,
                trigger_payload=e.trigger_payload,
                context=e.context,
                node_executions=e.node_executions,
                created_at=e.created_at.isoformat(),
                updated_at=e.updated_at.isoformat(),
            )
            for e in executions
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/executions/{execution_id}", response_model=WorkflowExecutionResponse)
async def get_workflow_execution(
    execution_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific workflow execution."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(WorkflowExecution).where(
            WorkflowExecution.id == UUID(execution_id),
            WorkflowExecution.workspace_id == workspace_id
        )
    )
    execution = result.scalar_one_or_none()
    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow execution not found",
        )

    return WorkflowExecutionResponse(
        id=str(execution.id),
        workflow_id=str(execution.workflow_id),
        input_data=execution.input_data,
        output_data=execution.output_data,
        variables=execution.variables,
        status=execution.status.value,
        current_node_id=execution.current_node_id,
        error_message=execution.error_message,
        error_node_id=execution.error_node_id,
        retry_count=execution.retry_count,
        started_at=execution.started_at.isoformat() if execution.started_at else None,
        completed_at=execution.completed_at.isoformat() if execution.completed_at else None,
        duration_ms=execution.duration_ms,
        triggered_by=execution.triggered_by,
        trigger_payload=execution.trigger_payload,
        context=execution.context,
        node_executions=execution.node_executions,
        created_at=execution.created_at.isoformat(),
        updated_at=execution.updated_at.isoformat(),
    )