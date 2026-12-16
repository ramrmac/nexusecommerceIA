"""Sales, CRM, and Campaign models."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, Boolean, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.sales import Campaign, LandingPage, Lead, Contact, Conversation
    from app.models.offer import Offer


class PipelineStage(str, enum.Enum):
    """Sales pipeline stages."""

    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"


class LeadSource(str, enum.Enum):
    """Lead source channels."""

    ORGANIC = "organic"
    PAID_SEARCH = "paid_search"
    PAID_SOCIAL = "paid_social"
    EMAIL = "email"
    REFERRAL = "referral"
    DIRECT = "direct"
    AFFILIATE = "affiliate"
    WHATSAPP = "whatsapp"
    CHAT_WIDGET = "chat_widget"
    LANDING_PAGE = "landing_page"
    MANUAL = "manual"


class LeadStatus(str, enum.Enum):
    """Lead status."""

    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    CONVERTED = "converted"
    LOST = "lost"


class Lead(BaseModel):
    """Lead/Prospect model."""

    __tablename__ = "leads"

    # Identification
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Source & Attribution
    source: Mapped[LeadSource] = mapped_column(default=LeadSource.DIRECT, nullable=False)
    source_detail: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # campaign name, keyword, etc.
    utm_source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_medium: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_campaign: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_content: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    utm_term: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    referrer_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    landing_page_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Tracking
    tracking_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    fingerprint: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # Browser fingerprint
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)

    # Qualification
    status: Mapped[LeadStatus] = mapped_column(default=LeadStatus.NEW, nullable=False, index=True)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 0-100
    pipeline_stage: Mapped[PipelineStage] = mapped_column(default=PipelineStage.NEW, nullable=False)
    estimated_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)

    # Product interest
    interested_product_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("products.id"), nullable=True)
    interested_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Consent & Communication
    consent_marketing: Mapped[bool] = mapped_column(default=False, nullable=False)
    consent_communications: Mapped[bool] = mapped_column(default=False, nullable=False)
    consent_timestamp: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    consent_ip: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)

    # Assignment
    assigned_to: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    assigned_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Timeline
    first_contact_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    last_activity_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    converted_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    lost_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    lost_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Metadata
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    custom_fields: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    campaign_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=True)
    campaign: Mapped[Optional["Campaign"]] = relationship("Campaign", back_populates="leads")
    landing_page_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("landing_pages.id"), nullable=True)
    landing_page: Mapped[Optional["LandingPage"]] = relationship("LandingPage", back_populates="leads")
    conversations: Mapped[List["Conversation"]] = relationship("Conversation", back_populates="lead")


class Contact(BaseModel):
    """Contact model (extended lead with full profile)."""

    __tablename__ = "contacts"

    # Basic info
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    whatsapp: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Company info
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    company_size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    company_website: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Address
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Social
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    twitter_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Preferences
    preferred_language: Mapped[str] = mapped_column(String(10), default="es", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="America/Mexico_City", nullable=False)
    communication_preferences: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Lifecycle
    lifecycle_stage: Mapped[str] = mapped_column(String(50), default="subscriber", nullable=False)  # subscriber, lead, mql, sql, opportunity, customer, evangelist
    lead_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_conversations: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_orders: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_revenue: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Assignment
    owner_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    owner: Mapped[Optional["User"]] = relationship("User")

    # Metadata
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    custom_fields: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    last_activity_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    lead_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True)
    lead: Mapped[Optional["Lead"]] = relationship("Lead")


class CampaignStatus(str, enum.Enum):
    """Campaign status."""

    DRAFT = "draft"
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class CampaignChannel(str, enum.Enum):
    """Campaign channel."""

    EMAIL = "email"
    SMS = "sms"
    WHATSAPP = "whatsapp"
    PUSH = "push"
    SOCIAL = "social"
    DISPLAY = "display"
    SEARCH = "search"
    AFFILIATE = "affiliate"
    DIRECT = "direct"


class Campaign(BaseModel):
    """Marketing campaign model."""

    __tablename__ = "campaigns"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Type & Channel
    channel: Mapped[CampaignChannel] = mapped_column(nullable=False, index=True)
    campaign_type: Mapped[str] = mapped_column(String(50), default="promotional", nullable=False)  # promotional, transactional, nurture, etc.

    # Status & Schedule
    status: Mapped[CampaignStatus] = mapped_column(default=CampaignStatus.DRAFT, nullable=False, index=True)
    starts_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    ends_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="America/Mexico_City", nullable=False)

    # Budget
    budget: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    spent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)

    # Targeting
    target_audience: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    target_products: Mapped[List[uuid.UUID]] = mapped_column(JSON, default=list, nullable=False)

    # Content
    subject: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    preview_text: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    template_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Tracking
    tracking_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    utm_parameters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Metrics
    sent_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    delivered_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    opened_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    clicked_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    converted_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    revenue: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_by_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by: Mapped["User"] = relationship("User")
    leads: Mapped[List["Lead"]] = relationship("Lead", back_populates="campaign")
    landing_pages: Mapped[List["LandingPage"]] = relationship("LandingPage", back_populates="campaign")
    offers: Mapped[List["Offer"]] = relationship("Offer", back_populates="campaign")


class LandingPageStatus(str, enum.Enum):
    """Landing page status."""

    DRAFT = "draft"
    PUBLISHED = "published"
    UNPUBLISHED = "unpublished"
    ARCHIVED = "archived"


class LandingPage(BaseModel):
    """Landing page model."""

    __tablename__ = "landing_pages"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Content
    html_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    json_content: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # Structured content for builder
    css_custom: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    js_custom: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # SEO
    meta_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    meta_description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    meta_keywords: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    og_image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Tracking
    tracking_code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # GTM, GA, FB Pixel, etc.
    utm_parameters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Status & Publishing
    status: Mapped[LandingPageStatus] = mapped_column(default=LandingPageStatus.DRAFT, nullable=False, index=True)
    published_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    published_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    custom_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # A/B Testing
    is_variant: Mapped[bool] = mapped_column(default=False, nullable=False)
    parent_page_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("landing_pages.id"), nullable=True)
    traffic_percentage: Mapped[int] = mapped_column(Integer, default=100, nullable=False)

    # Metrics
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unique_visitors: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversion_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    campaign_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=True)
    campaign: Mapped[Optional["Campaign"]] = relationship("Campaign", back_populates="landing_pages")
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("products.id"), nullable=True)
    leads: Mapped[List["Lead"]] = relationship("Lead", back_populates="landing_page")
    variants: Mapped[List["LandingPage"]] = relationship("LandingPage", back_populates="parent_page")
    parent_page: Mapped[Optional["LandingPage"]] = relationship("LandingPage", back_populates="variants", remote_side="LandingPage.id")