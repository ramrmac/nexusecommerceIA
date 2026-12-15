"""Analytics and reporting models."""

import enum
import uuid
from datetime import datetime, date
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, Date, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.analytics import AnalyticsSnapshot, Report


class AnalyticsPeriod(str, enum.Enum):
    """Analytics aggregation period."""

    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class MetricType(str, enum.Enum):
    """Type of metric."""

    COUNTER = "counter"
    GAUGE = "gauge"
    RATE = "rate"
    DURATION = "duration"
    REVENUE = "revenue"
    PERCENTAGE = "percentage"


class AnalyticsSnapshot(BaseModel):
    """Pre-aggregated analytics snapshot for fast dashboard queries."""

    __tablename__ = "analytics_snapshots"

    # Dimensions
    period: Mapped[AnalyticsPeriod] = mapped_column(default=AnalyticsPeriod.DAILY, nullable=False, index=True)
    period_start: Mapped[datetime] = mapped_column(nullable=False, index=True)
    period_end: Mapped[datetime] = mapped_column(nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    # Metrics - Traffic
    sessions: Mapped[int] = mapped_column(Integer, default=0)
    unique_visitors: Mapped[int] = mapped_column(Integer, default=0)
    page_views: Mapped[int] = mapped_column(Integer, default=0)
    bounce_rate: Mapped[float] = mapped_column(Float, default=0.0)
    avg_session_duration: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Leads
    leads_total: Mapped[int] = mapped_column(Integer, default=0)
    leads_new: Mapped[int] = mapped_column(Integer, default=0)
    leads_qualified: Mapped[int] = mapped_column(Integer, default=0)
    leads_converted: Mapped[int] = mapped_column(Integer, default=0)
    lead_conversion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    cost_per_lead: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Sales
    orders_total: Mapped[int] = mapped_column(Integer, default=0)
    revenue_gross: Mapped[float] = mapped_column(Float, default=0.0)
    revenue_net: Mapped[float] = mapped_column(Float, default=0.0)
    avg_order_value: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Affiliate
    affiliate_clicks: Mapped[int] = mapped_column(Integer, default=0)
    affiliate_conversions: Mapped[int] = mapped_column(Integer, default=0)
    affiliate_conversion_rate: Mapped[float] = mapped_column(Float, default=0.0)
    affiliate_commissions_estimated: Mapped[float] = mapped_column(Float, default=0.0)
    affiliate_commissions_confirmed: Mapped[float] = mapped_column(Float, default=0.0)
    affiliate_epc: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Payments
    payments_initiated: Mapped[int] = mapped_column(Integer, default=0)
    payments_confirmed: Mapped[int] = mapped_column(Integer, default=0)
    payments_failed: Mapped[int] = mapped_column(Integer, default=0)
    payment_success_rate: Mapped[float] = mapped_column(Float, default=0.0)
    payment_volume: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Conversations
    conversations_total: Mapped[int] = mapped_column(Integer, default=0)
    conversations_resolved_bot: Mapped[int] = mapped_column(Integer, default=0)
    conversations_escalated: Mapped[int] = mapped_column(Integer, default=0)
    avg_resolution_time_minutes: Mapped[float] = mapped_column(Float, default=0.0)
    satisfaction_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Metrics - Campaigns
    campaigns_active: Mapped[int] = mapped_column(Integer, default=0)
    campaign_spend: Mapped[float] = mapped_column(Float, default=0.0)
    campaign_revenue: Mapped[float] = mapped_column(Float, default=0.0)
    campaign_roas: Mapped[float] = mapped_column(Float, default=0.0)

    # Breakdowns (JSON for flexibility)
    by_channel: Mapped[dict] = mapped_column(JSON, default=dict)
    by_campaign: Mapped[dict] = mapped_column(JSON, default=dict)
    by_product: Mapped[dict] = mapped_column(JSON, default=dict)
    by_niche: Mapped[dict] = mapped_column(JSON, default=dict)
    by_country: Mapped[dict] = mapped_column(JSON, default=dict)
    by_device: Mapped[dict] = mapped_column(JSON, default=dict)

    # Metadata
    is_finalized: Mapped[bool] = mapped_column(default=False, nullable=False)
    computed_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False, index=True)
    workspace: Mapped["Workspace"] = relationship("Workspace")

    __table_args__ = (
        UniqueConstraint("workspace_id", "period", "date", name="uq_analytics_snapshot_workspace_period_date"),
        Index("ix_analytics_workspace_date", "workspace_id", "date"),
    )


class ReportStatus(str, enum.Enum):
    """Report generation status."""

    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPIRED = "expired"


class ReportFormat(str, enum.Enum):
    """Report export format."""

    CSV = "csv"
    EXCEL = "xlsx"
    PDF = "pdf"
    JSON = "json"


class Report(BaseModel):
    """Scheduled or on-demand report."""

    __tablename__ = "reports"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    report_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # executive, campaign, product, agent, etc.

    # Schedule
    is_scheduled: Mapped[bool] = mapped_column(default=False, nullable=False)
    schedule_cron: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    schedule_timezone: Mapped[str] = mapped_column(String(50), default="America/Mexico_City", nullable=False)

    # Filters & Configuration
    filters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    dimensions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    metrics: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    date_range: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # {start: ..., end: ..., preset: ...}

    # Output
    format: Mapped[ReportFormat] = mapped_column(default=ReportFormat.CSV, nullable=False)
    recipients: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)  # emails
    include_charts: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Status
    status: Mapped[ReportStatus] = mapped_column(default=ReportStatus.PENDING, nullable=False)
    file_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Execution
    last_generated_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    next_generation_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    generation_duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_by_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by: Mapped["User"] = relationship("User")


class FunnelStep(BaseModel):
    """Conversion funnel step definition."""

    __tablename__ = "funnel_steps"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    event_name: Mapped[str] = mapped_column(String(100), nullable=False)  # Event that marks this step
    event_filters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_required: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Relationships
    funnel_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("funnels.id"), nullable=False)
    funnel: Mapped["Funnel"] = relationship("Funnel", back_populates="steps")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")


class Funnel(BaseModel):
    """Conversion funnel definition."""

    __tablename__ = "funnels"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    steps: Mapped[List["FunnelStep"]] = relationship("FunnelStep", back_populates="funnel", cascade="all, delete-orphan", order_by="FunnelStep.step_order")