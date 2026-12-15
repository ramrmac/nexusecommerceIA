"""Audit log model."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.user import User


class AuditSeverity(str, enum.Enum):
    """Audit log severity."""

    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AuditLog(BaseModel):
    """Audit log entry for compliance and debugging."""

    __tablename__ = "audit_logs"

    # Actor
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    user_name: Mapped[str] = mapped_column(String(255), nullable=False)
    user_role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Action
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # CREATE, UPDATE, DELETE, LOGIN, etc.
    resource: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # product, transaction, user, etc.
    resource_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    # Changes
    changes: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # {field: {from: x, to: y}}
    old_values: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    new_values: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Context
    request_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    endpoint: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    method: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Severity
    severity: Mapped[AuditSeverity] = mapped_column(default=AuditSeverity.INFO, nullable=False, index=True)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Metadata
    meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    user: Mapped[Optional["User"]] = relationship("User")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")

    __table_args__ = (
        Index("ix_audit_logs_workspace_action", "workspace_id", "action"),
        Index("ix_audit_logs_workspace_resource", "workspace_id", "resource"),
        Index("ix_audit_logs_user_timestamp", "user_id", "created_at"),
    )