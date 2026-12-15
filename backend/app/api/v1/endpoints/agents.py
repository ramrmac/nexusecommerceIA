"""AI Agents endpoints."""

from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.agent import (
    Agent,
    AgentType,
    AgentStatus,
    AgentCapability,
    AgentTask,
    AgentTaskStatus,
    AgentCollaboration,
    CollaborationType,
)
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


# Agent Schemas
class AgentCreate(BaseModel):
    name: str
    description: str | None = None
    type: AgentType
    system_prompt: str
    model: str = "qwen3.5:9b"
    temperature: float = 0.7
    max_tokens: int = 4096
    tools: List[str] = []
    config: dict = {}
    can_delegate: bool = False
    delegation_rules: dict = {}
    memory_enabled: bool = True
    memory_window: int = 20
    use_cva: bool = True


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    system_prompt: str | None = None
    model: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    tools: List[str] | None = None
    config: dict | None = None
    can_delegate: bool | None = None
    delegation_rules: dict | None = None
    memory_enabled: bool | None = None
    memory_window: int | None = None
    use_cva: bool | None = None
    status: AgentStatus | None = None


class AgentCapabilityCreate(BaseModel):
    name: str
    description: str
    input_schema: dict = {}
    output_schema: dict = {}
    requires_human_approval: bool = False
    estimated_duration_ms: int = 0
    cost_estimate: float = 0.0


class AgentCapabilityResponse(BaseModel):
    id: str
    name: str
    description: str
    input_schema: dict
    output_schema: dict
    requires_human_approval: bool
    estimated_duration_ms: int
    cost_estimate: float
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class AgentResponse(BaseModel):
    id: str
    name: str
    slug: str
    description: str | None
    type: str
    status: str
    system_prompt: str
    model: str
    temperature: float
    max_tokens: int
    tools: List[str]
    config: dict
    can_delegate: bool
    delegation_rules: dict
    memory_enabled: bool
    memory_window: int
    use_cva: bool
    total_executions: int
    success_rate: float
    average_duration_ms: int
    last_execution_at: str | None
    error_rate: float
    total_cost: float
    capabilities: List[AgentCapabilityResponse] = []
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedAgents(BaseModel):
    items: List[AgentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Agent Task Schemas
class AgentTaskCreate(BaseModel):
    objective: str
    input_data: dict = {}
    context: dict = {}
    priority: int = 5
    requires_approval: bool = False


class AgentTaskResponse(BaseModel):
    id: str
    agent_id: str
    objective: str
    input_data: dict
    context: dict
    status: str
    priority: int
    model_used: str | None
    tokens_input: int
    tokens_output: int
    cost: float
    output_data: dict | None
    error_message: str | None
    requires_approval: bool
    approved_by: str | None
    approved_at: str | None
    parent_task_id: str | None
    delegation_id: str | None
    started_at: str | None
    completed_at: str | None
    duration_ms: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PaginatedAgentTasks(BaseModel):
    items: List[AgentTaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# Agent Collaboration Schemas
class AgentCollaborationCreate(BaseModel):
    from_agent_id: str
    to_agent_id: str
    type: CollaborationType = CollaborationType.SEQUENTIAL
    config: dict = {}
    condition: str | None = None
    priority: int = 0


class AgentCollaborationResponse(BaseModel):
    id: str
    from_agent_id: str
    to_agent_id: str
    type: str
    config: dict
    condition: str | None
    is_active: bool
    priority: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Agent Endpoints
@router.get("", response_model=PaginatedAgents)
async def list_agents(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: AgentType | None = Query(None),
    status: AgentStatus | None = Query(None),
    search: str | None = Query(None),
):
    """List agents."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Agent).where(Agent.workspace_id == workspace_id)

    if type:
        query = query.where(Agent.type == type)
    if status:
        query = query.where(Agent.status == status)
    if search:
        query = query.where(Agent.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Agent.created_at.desc())
    result = await db.execute(query)
    agents = result.scalars().all()

    # Get capabilities for each agent
    agent_ids = [a.id for a in agents]
    capabilities_map = {}
    if agent_ids:
        cap_result = await db.execute(
            select(AgentCapability).where(AgentCapability.agent_id.in_(agent_ids))
        )
        for cap in cap_result.scalars().all():
            if str(cap.agent_id) not in capabilities_map:
                capabilities_map[str(cap.agent_id)] = []
            capabilities_map[str(cap.agent_id)].append(
                AgentCapabilityResponse(
                    id=str(cap.id),
                    name=cap.name,
                    description=cap.description,
                    input_schema=cap.input_schema,
                    output_schema=cap.output_schema,
                    requires_human_approval=cap.requires_human_approval,
                    estimated_duration_ms=cap.estimated_duration_ms,
                    cost_estimate=cap.cost_estimate,
                    created_at=cap.created_at.isoformat(),
                    updated_at=cap.updated_at.isoformat(),
                )
            )

    return PaginatedAgents(
        items=[
            AgentResponse(
                id=str(a.id),
                name=a.name,
                slug=a.slug,
                description=a.description,
                type=a.type.value,
                status=a.status.value,
                system_prompt=a.system_prompt,
                model=a.model,
                temperature=a.temperature,
                max_tokens=a.max_tokens,
                tools=a.tools,
                config=a.config,
                can_delegate=a.can_delegate,
                delegation_rules=a.delegation_rules,
                memory_enabled=a.memory_enabled,
                memory_window=a.memory_window,
                use_cva=a.use_cva,
                total_executions=a.total_executions,
                success_rate=a.success_rate,
                average_duration_ms=a.average_duration_ms,
                last_execution_at=a.last_execution_at.isoformat() if a.last_execution_at else None,
                error_rate=a.error_rate,
                total_cost=a.total_cost,
                capabilities=capabilities_map.get(str(a.id), []),
                created_at=a.created_at.isoformat(),
                updated_at=a.updated_at.isoformat(),
            )
            for a in agents
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new agent."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    import re
    slug = re.sub(r'[^a-z0-9]+', '-', agent_data.name.lower()).strip('-')
    base_slug = slug
    counter = 1
    while True:
        result = await db.execute(
            select(Agent).where(
                Agent.slug == slug,
                Agent.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    agent = Agent(
        **agent_data.model_dump(),
        slug=slug,
        workspace_id=workspace_id,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)

    return AgentResponse(
        id=str(agent.id),
        name=agent.name,
        slug=agent.slug,
        description=agent.description,
        type=agent.type.value,
        status=agent.status.value,
        system_prompt=agent.system_prompt,
        model=agent.model,
        temperature=agent.temperature,
        max_tokens=agent.max_tokens,
        tools=agent.tools,
        config=agent.config,
        can_delegate=agent.can_delegate,
        delegation_rules=agent.delegation_rules,
        memory_enabled=agent.memory_enabled,
        memory_window=agent.memory_window,
        use_cva=agent.use_cva,
        total_executions=agent.total_executions,
        success_rate=agent.success_rate,
        average_duration_ms=agent.average_duration_ms,
        last_execution_at=agent.last_execution_at.isoformat() if agent.last_execution_at else None,
        error_rate=agent.error_rate,
        total_cost=agent.total_cost,
        capabilities=[],
        created_at=agent.created_at.isoformat(),
        updated_at=agent.updated_at.isoformat(),
    )


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    # Get capabilities
    cap_result = await db.execute(
        select(AgentCapability).where(AgentCapability.agent_id == agent.id)
    )
    capabilities = cap_result.scalars().all()

    return AgentResponse(
        id=str(agent.id),
        name=agent.name,
        slug=agent.slug,
        description=agent.description,
        type=agent.type.value,
        status=agent.status.value,
        system_prompt=agent.system_prompt,
        model=agent.model,
        temperature=agent.temperature,
        max_tokens=agent.max_tokens,
        tools=agent.tools,
        config=agent.config,
        can_delegate=agent.can_delegate,
        delegation_rules=agent.delegation_rules,
        memory_enabled=agent.memory_enabled,
        memory_window=agent.memory_window,
        use_cva=agent.use_cva,
        total_executions=agent.total_executions,
        success_rate=agent.success_rate,
        average_duration_ms=agent.average_duration_ms,
        last_execution_at=agent.last_execution_at.isoformat() if agent.last_execution_at else None,
        error_rate=agent.error_rate,
        total_cost=agent.total_cost,
        capabilities=[
            AgentCapabilityResponse(
                id=str(c.id),
                name=c.name,
                description=c.description,
                input_schema=c.input_schema,
                output_schema=c.output_schema,
                requires_human_approval=c.requires_human_approval,
                estimated_duration_ms=c.estimated_duration_ms,
                cost_estimate=c.cost_estimate,
                created_at=c.created_at.isoformat(),
                updated_at=c.updated_at.isoformat(),
            )
            for c in capabilities
        ],
        created_at=agent.created_at.isoformat(),
        updated_at=agent.updated_at.isoformat(),
    )


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    update_data = agent_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(agent, field, value)

    await db.commit()
    await db.refresh(agent)

    return AgentResponse(
        id=str(agent.id),
        name=agent.name,
        slug=agent.slug,
        description=agent.description,
        type=agent.type.value,
        status=agent.status.value,
        system_prompt=agent.system_prompt,
        model=agent.model,
        temperature=agent.temperature,
        max_tokens=agent.max_tokens,
        tools=agent.tools,
        config=agent.config,
        can_delegate=agent.can_delegate,
        delegation_rules=agent.delegation_rules,
        memory_enabled=agent.memory_enabled,
        memory_window=agent.memory_window,
        use_cva=agent.use_cva,
        total_executions=agent.total_executions,
        success_rate=agent.success_rate,
        average_duration_ms=agent.average_duration_ms,
        last_execution_at=agent.last_execution_at.isoformat() if agent.last_execution_at else None,
        error_rate=agent.error_rate,
        total_cost=agent.total_cost,
        capabilities=[],
        created_at=agent.created_at.isoformat(),
        updated_at=agent.updated_at.isoformat(),
    )


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    await db.delete(agent)
    await db.commit()


# Agent Capability Endpoints
@router.post("/{agent_id}/capabilities", response_model=AgentCapabilityResponse, status_code=status.HTTP_201_CREATED)
async def add_agent_capability(
    agent_id: str,
    capability_data: AgentCapabilityCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a capability to an agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    capability = AgentCapability(
        **capability_data.model_dump(),
        agent_id=agent.id,
        workspace_id=workspace_id,
    )
    db.add(capability)
    await db.commit()
    await db.refresh(capability)

    return AgentCapabilityResponse(
        id=str(capability.id),
        name=capability.name,
        description=capability.description,
        input_schema=capability.input_schema,
        output_schema=capability.output_schema,
        requires_human_approval=capability.requires_human_approval,
        estimated_duration_ms=capability.estimated_duration_ms,
        cost_estimate=capability.cost_estimate,
        created_at=capability.created_at.isoformat(),
        updated_at=capability.updated_at.isoformat(),
    )


# Agent Task Endpoints
@router.post("/{agent_id}/tasks", response_model=AgentTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_agent_task(
    agent_id: str,
    task_data: AgentTaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a task for an agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    task = AgentTask(
        agent_id=agent.id,
        **task_data.model_dump(),
        workspace_id=workspace_id,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    return AgentTaskResponse(
        id=str(task.id),
        agent_id=str(task.agent_id),
        objective=task.objective,
        input_data=task.input_data,
        context=task.context,
        status=task.status.value,
        priority=task.priority,
        model_used=task.model_used,
        tokens_input=task.tokens_input,
        tokens_output=task.tokens_output,
        cost=task.cost,
        output_data=task.output_data,
        error_message=task.error_message,
        requires_approval=task.requires_approval,
        approved_by=str(task.approved_by) if task.approved_by else None,
        approved_at=task.approved_at.isoformat() if task.approved_at else None,
        parent_task_id=str(task.parent_task_id) if task.parent_task_id else None,
        delegation_id=task.delegation_id,
        started_at=task.started_at.isoformat() if task.started_at else None,
        completed_at=task.completed_at.isoformat() if task.completed_at else None,
        duration_ms=task.duration_ms,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


@router.get("/{agent_id}/tasks", response_model=PaginatedAgentTasks)
async def list_agent_tasks(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: AgentTaskStatus | None = Query(None),
):
    """List tasks for an agent."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    query = select(AgentTask).where(AgentTask.agent_id == agent.id)

    if status:
        query = query.where(AgentTask.status == status)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(AgentTask.created_at.desc())
    result = await db.execute(query)
    tasks = result.scalars().all()

    return PaginatedAgentTasks(
        items=[
            AgentTaskResponse(
                id=str(t.id),
                agent_id=str(t.agent_id),
                objective=t.objective,
                input_data=t.input_data,
                context=t.context,
                status=t.status.value,
                priority=t.priority,
                model_used=t.model_used,
                tokens_input=t.tokens_input,
                tokens_output=t.tokens_output,
                cost=t.cost,
                output_data=t.output_data,
                error_message=t.error_message,
                requires_approval=t.requires_approval,
                approved_by=str(t.approved_by) if t.approved_by else None,
                approved_at=t.approved_at.isoformat() if t.approved_at else None,
                parent_task_id=str(t.parent_task_id) if t.parent_task_id else None,
                delegation_id=t.delegation_id,
                started_at=t.started_at.isoformat() if t.started_at else None,
                completed_at=t.completed_at.isoformat() if t.completed_at else None,
                duration_ms=t.duration_ms,
                created_at=t.created_at.isoformat(),
                updated_at=t.updated_at.isoformat(),
            )
            for t in tasks
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


# Agent Collaboration Endpoints
@router.post("/collaborations", response_model=AgentCollaborationResponse, status_code=status.HTTP_201_CREATED)
async def create_collaboration(
    collaboration_data: AgentCollaborationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a collaboration between agents."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    # Verify both agents exist and belong to workspace
    for agent_id in [collaboration_data.from_agent_id, collaboration_data.to_agent_id]:
        result = await db.execute(
            select(Agent).where(
                Agent.id == UUID(agent_id),
                Agent.workspace_id == workspace_id
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent {agent_id} not found",
            )

    collaboration = AgentCollaboration(
        from_agent_id=UUID(collaboration_data.from_agent_id),
        to_agent_id=UUID(collaboration_data.to_agent_id),
        **collaboration_data.model_dump(exclude={"from_agent_id", "to_agent_id"}),
        workspace_id=workspace_id,
    )
    db.add(collaboration)
    await db.commit()
    await db.refresh(collaboration)

    return AgentCollaborationResponse(
        id=str(collaboration.id),
        from_agent_id=str(collaboration.from_agent_id),
        to_agent_id=str(collaboration.to_agent_id),
        type=collaboration.type.value,
        config=collaboration.config,
        condition=collaboration.condition,
        is_active=collaboration.is_active,
        priority=collaboration.priority,
        created_at=collaboration.created_at.isoformat(),
        updated_at=collaboration.updated_at.isoformat(),
    )


@router.get("/{agent_id}/collaborations", response_model=List[AgentCollaborationResponse])
async def list_agent_collaborations(
    agent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List collaborations for an agent (both incoming and outgoing)."""
    from uuid import UUID
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None

    result = await db.execute(
        select(Agent).where(
            Agent.id == UUID(agent_id),
            Agent.workspace_id == workspace_id
        )
    )
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found",
        )

    # Get outgoing
    out_result = await db.execute(
        select(AgentCollaboration).where(
            AgentCollaboration.from_agent_id == agent.id,
            AgentCollaboration.workspace_id == workspace_id
        )
    )
    outgoing = out_result.scalars().all()

    # Get incoming
    in_result = await db.execute(
        select(AgentCollaboration).where(
            AgentCollaboration.to_agent_id == agent.id,
            AgentCollaboration.workspace_id == workspace_id
        )
    )
    incoming = in_result.scalars().all()

    all_collabs = list(outgoing) + list(incoming)

    return [
        AgentCollaborationResponse(
            id=str(c.id),
            from_agent_id=str(c.from_agent_id),
            to_agent_id=str(c.to_agent_id),
            type=c.type.value,
            config=c.config,
            condition=c.condition,
            is_active=c.is_active,
            priority=c.priority,
            created_at=c.created_at.isoformat(),
            updated_at=c.updated_at.isoformat(),
        )
        for c in all_collabs
    ]