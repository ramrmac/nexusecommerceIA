"""Workflow and automation models."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, JSON, Boolean, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.workflow import Workflow, WorkflowExecution


class WorkflowStatus(str, enum.Enum):
    """Workflow status."""

    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"
    ERROR = "error"


class WorkflowTriggerType(str, enum.Enum):
    """Workflow trigger types."""

    MANUAL = "manual"
    SCHEDULE = "schedule"
    WEBHOOK = "webhook"
    EVENT = "event"  # lead_created, payment_confirmed, etc.
    API = "api"


class WorkflowNodeType(str, enum.Enum):
    """Workflow node types."""

    START = "start"
    END = "end"
    CONDITION = "condition"
    ACTION = "action"
    DELAY = "delay"
    WEBHOOK = "webhook"
    AGENT_TASK = "agent_task"
    NOTIFICATION = "notification"
    TRANSFORM = "transform"


class Workflow(BaseModel):
    """Workflow definition."""

    __tablename__ = "workflows"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[WorkflowStatus] = mapped_column(default=WorkflowStatus.DRAFT, nullable=False, index=True)

    # Trigger
    trigger_type: Mapped[WorkflowTriggerType] = mapped_column(default=WorkflowTriggerType.MANUAL, nullable=False)
    trigger_config: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # cron, event_type, webhook_path, etc.

    # Definition
    nodes: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)  # Node definitions
    edges: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)  # Connections between nodes
    variables: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # Workflow variables

    # Settings
    max_concurrent_executions: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    timeout_seconds: Mapped[int] = mapped_column(Integer, default=300, nullable=False)
    retry_policy: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    continue_on_error: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Versioning
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_template: Mapped[bool] = mapped_column(default=False, nullable=False)
    parent_workflow_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=True)

    # Metrics
    total_executions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    successful_executions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_executions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_executed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    avg_execution_time_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_by_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by: Mapped["User"] = relationship("User")
    executions: Mapped[List["WorkflowExecution"]] = relationship("WorkflowExecution", back_populates="workflow")
    child_workflows: Mapped[List["Workflow"]] = relationship("Workflow", back_populates="parent_workflow")
    parent_workflow: Mapped[Optional["Workflow"]] = relationship("Workflow", back_populates="child_workflows", remote_side="Workflow.id")


class WorkflowExecutionStatus(str, enum.Enum):
    """Workflow execution status."""

    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"
    PAUSED = "paused"


class WorkflowExecution(BaseModel):
    """Workflow execution instance."""

    __tablename__ = "workflow_executions"

    workflow_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False, index=True)

    # Input/Output
    input_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    output_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    variables: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Status
    status: Mapped[WorkflowExecutionStatus] = mapped_column(default=WorkflowExecutionStatus.PENDING, nullable=False, index=True)
    current_node_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Error handling
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_node_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(Integer, default=3, nullable=False)

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Node executions
    node_executions: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)

    # Context
    triggered_by: Mapped[str] = mapped_column(String(50), nullable=False)  # manual, schedule, webhook, event, api
    trigger_payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    context: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    workflow: Mapped["Workflow"] = relationship("Workflow", back_populates="executions")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    triggered_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)