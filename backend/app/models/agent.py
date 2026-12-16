"""AI Agent models for multi-agent architecture."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.agent import Agent, AgentTask, AgentCollaboration


class AgentType(str, enum.Enum):
    """Agent types in the system."""

    ORCHESTRATOR = "orchestrator"
    MARKET = "market"
    AFFILIATE = "affiliate"
    PRODUCT = "product"
    SALES = "sales"
    CHAT = "chat"
    PAYMENT = "payment"
    ANALYTICS = "analytics"


class AgentStatus(str, enum.Enum):
    """Agent status."""

    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"
    MAINTENANCE = "maintenance"
    INITIALIZING = "initializing"
    OFFLINE = "offline"


class AgentCapability(BaseModel):
    """Agent capability definition."""

    __tablename__ = "agent_capabilities"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    input_schema: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    output_schema: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    requires_human_approval: Mapped[bool] = mapped_column(default=False, nullable=False)
    estimated_duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost_estimate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    agent_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    agent: Mapped["Agent"] = relationship("Agent", back_populates="capabilities")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")


class Agent(BaseModel):
    """AI Agent model."""

    __tablename__ = "agents"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    type: Mapped[AgentType] = mapped_column(nullable=False, index=True)
    status: Mapped[AgentStatus] = mapped_column(default=AgentStatus.INITIALIZING, nullable=False)

    # Configuration
    system_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(String(100), default="qwen3.5:9b", nullable=False)
    temperature: Mapped[float] = mapped_column(default=0.7, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, default=4096, nullable=False)
    tools: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Delegation
    can_delegate: Mapped[bool] = mapped_column(default=False, nullable=False)
    delegation_rules: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Memory/Context
    memory_enabled: Mapped[bool] = mapped_column(default=True, nullable=False)
    memory_window: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    use_cva: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Metrics
    total_executions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    average_duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_execution_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    error_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_cost: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    capabilities: Mapped[List["AgentCapability"]] = relationship("AgentCapability", back_populates="agent", cascade="all, delete-orphan")
    outgoing_collaborations: Mapped[List["AgentCollaboration"]] = relationship(
        "AgentCollaboration",
        foreign_keys="AgentCollaboration.from_agent_id",
        back_populates="from_agent",
    )
    incoming_collaborations: Mapped[List["AgentCollaboration"]] = relationship(
        "AgentCollaboration",
        foreign_keys="AgentCollaboration.to_agent_id",
        back_populates="to_agent",
    )
    tasks: Mapped[List["AgentTask"]] = relationship(
        "AgentTask", foreign_keys="AgentTask.agent_id", back_populates="agent"
    )


class AgentTaskStatus(str, enum.Enum):
    """Agent task execution status."""

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REQUIRES_APPROVAL = "requires_approval"


class AgentTask(BaseModel):
    """Agent task execution record."""

    __tablename__ = "agent_tasks"

    # Task definition
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    input_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    context: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Execution
    status: Mapped[AgentTaskStatus] = mapped_column(default=AgentTaskStatus.PENDING, nullable=False, index=True)
    priority: Mapped[int] = mapped_column(Integer, default=5, nullable=False)  # 1-10

    # Model used
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_input: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tokens_output: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cost: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Results
    output_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Approval
    requires_approval: Mapped[bool] = mapped_column(default=False, nullable=False)
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    approval_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Delegation
    parent_task_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agent_tasks.id"), nullable=True)
    delegation_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    delegated_from_agent_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=True)

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    agent_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False, index=True)
    agent: Mapped["Agent"] = relationship(
        "Agent", foreign_keys=[agent_id], back_populates="tasks"
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    parent_task: Mapped[Optional["AgentTask"]] = relationship("AgentTask", back_populates="sub_tasks", remote_side="AgentTask.id")
    sub_tasks: Mapped[List["AgentTask"]] = relationship("AgentTask", back_populates="parent_task")


class CollaborationType(str, enum.Enum):
    """Type of agent collaboration."""

    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    FEEDBACK = "feedback"
    SUPERVISION = "supervision"


class AgentCollaboration(BaseModel):
    """Collaboration edge between agents."""

    __tablename__ = "agent_collaborations"

    from_agent_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    to_agent_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)

    type: Mapped[CollaborationType] = mapped_column(default=CollaborationType.SEQUENTIAL, nullable=False)
    config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    condition: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # For conditional collaboration
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    from_agent: Mapped["Agent"] = relationship("Agent", foreign_keys=[from_agent_id], back_populates="outgoing_collaborations")
    to_agent: Mapped["Agent"] = relationship("Agent", foreign_keys=[to_agent_id], back_populates="incoming_collaborations")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")