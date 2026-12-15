"""Market intelligence and product models."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.market import AffiliateNetwork, Product, MarketOpportunity


class MarketOpportunityStatus(str, enum.Enum):
    """Status of a market opportunity."""

    DISCOVERED = "discovered"
    ANALYZING = "analyzing"
    EVALUATED = "evaluated"
    SELECTED = "selected"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class CompetitionLevel(str, enum.Enum):
    """Competition level for a niche."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class MarketOpportunity(BaseModel):
    """Market niche/opportunity discovered by Market Intelligence."""

    __tablename__ = "market_opportunities"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Demand metrics
    demand_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0-100
    search_volume: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    trend_direction: Mapped[str] = mapped_column(String(20), default="stable")  # up, down, stable
    seasonality_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Competition
    competition_level: Mapped[CompetitionLevel] = mapped_column(default=CompetitionLevel.MEDIUM, nullable=False)
    competitor_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    top_competitors: Mapped[List[dict]] = mapped_column(JSON, default=list, nullable=False)

    # Opportunity scoring
    opportunity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0-100
    profit_potential: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    entry_barriers: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    recommendations: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Source tracking
    source: Mapped[str] = mapped_column(String(100), nullable=False)  # google_trends, semrush, manual, etc.
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    source_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    last_analyzed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Status
    status: Mapped[MarketOpportunityStatus] = mapped_column(default=MarketOpportunityStatus.DISCOVERED, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")


class AffiliateNetworkType(str, enum.Enum):
    """Type of affiliate network."""

    CPA = "cpa"  # Cost Per Action
    CPS = "cps"  # Cost Per Sale
    CPL = "cpl"  # Cost Per Lead
    HYBRID = "hybrid"


class AffiliateNetwork(BaseModel):
    """Affiliate network/platform (Awin, Amazon, CJ, etc.)."""

    __tablename__ = "affiliate_networks"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    network_type: Mapped[AffiliateNetworkType] = mapped_column(default=AffiliateNetworkType.CPS, nullable=False)

    # Configuration
    api_base_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    tracking_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    supports_deeplinking: Mapped[bool] = mapped_column(default=True, nullable=False)
    supports_subid: Mapped[bool] = mapped_column(default=True, nullable=False)
    max_subid_length: Mapped[int] = mapped_column(Integer, default=64, nullable=False)

    # Commission & Payment
    default_commission_type: Mapped[str] = mapped_column(String(50), default="percentage", nullable=False)
    default_commission_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    payment_frequency: Mapped[str] = mapped_column(String(50), default="monthly", nullable=False)  # weekly, monthly, net30, etc.
    payment_threshold: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)

    # Tracking
    cookie_duration_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    attribution_model: Mapped[str] = mapped_column(String(50), default="last_click", nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_sandbox: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Sync
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    sync_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    sync_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    products: Mapped[List["Product"]] = relationship("Product", back_populates="network", lazy="dynamic")


class ProductStatus(str, enum.Enum):
    """Product status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"
    PENDING_REVIEW = "pending_review"


class Product(BaseModel):
    """Affiliate product model."""

    __tablename__ = "products"

    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    short_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Categorization
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    brand: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tags: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Media
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    gallery_urls: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    video_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Pricing
    price: Mapped[float] = mapped_column(Float, nullable=False)
    original_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)
    discount_percentage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Affiliate details
    affiliate_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    commission_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # Percentage or fixed
    commission_type: Mapped[str] = mapped_column(String(50), default="percentage", nullable=False)
    commission_fixed: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    epc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Earnings Per Click
    conversion_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Tracking
    tracking_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    subid_template: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Network restrictions
    allowed_countries: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    restricted_countries: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    allowed_traffic_sources: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    requires_approval: Mapped[bool] = mapped_column(default=False, nullable=False)

    # AI/Analysis
    ai_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0-100
    ai_recommendations: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    advantages: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    disadvantages: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Metrics
    clicks_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    revenue_generated: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    trend: Mapped[str] = mapped_column(String(20), default="stable", nullable=False)  # up, down, stable

    # Status
    status: Mapped[ProductStatus] = mapped_column(default=ProductStatus.ACTIVE, nullable=False)
    is_featured: Mapped[bool] = mapped_column(default=False, nullable=False)
    last_synced_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Relationships
    network_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("affiliate_networks.id"), nullable=False)
    network: Mapped["AffiliateNetwork"] = relationship("AffiliateNetwork", back_populates="products")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")

    # Market opportunity link
    market_opportunity_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("market_opportunities.id"), nullable=True)
    market_opportunity: Mapped[Optional["MarketOpportunity"]] = relationship("MarketOpportunity")


class ProductEvaluation(BaseModel):
    """Product evaluation/scoring record."""

    __tablename__ = "product_evaluations"

    product_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    evaluator_type: Mapped[str] = mapped_column(String(50), nullable=False)  # ai, human, hybrid
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100

    # Detailed scores
    demand_score: Mapped[float] = mapped_column(Float, default=0.0)
    competition_score: Mapped[float] = mapped_column(Float, default=0.0)
    commission_score: Mapped[float] = mapped_column(Float, default=0.0)
    conversion_score: Mapped[float] = mapped_column(Float, default=0.0)
    quality_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Factors
    positive_factors: Mapped[List[str]] = mapped_column(JSON, default=list)
    negative_factors: Mapped[List[str]] = mapped_column(JSON, default=list)
    risk_factors: Mapped[List[str]] = mapped_column(JSON, default=list)

    # Recommendation
    recommendation: Mapped[str] = mapped_column(String(50), nullable=False)  # promote, test, avoid
    confidence: Mapped[float] = mapped_column(Float, default=0.0)  # 0-1

    # Metadata
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evaluated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    # Relationships
    product: Mapped["Product"] = relationship("Product")
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")