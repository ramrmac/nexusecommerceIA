"""Market intelligence research models (NEXUS-005 Fase A)."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel


class ResearchSourceType(str, enum.Enum):
    """Tipo de origen del dato de investigación."""

    VERIFIED = "verified"       # Fuente verificada
    AUTOMATIC = "automatic"     # Dato obtenido automáticamente
    USER = "user"               # Dato aportado por el usuario
    ESTIMATE = "estimate"       # Estimación
    HYPOTHESIS = "hypothesis"   # Hipótesis


class ResearchStatus(str, enum.Enum):
    """Estado de una investigación."""

    PENDING = "pending"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class MarketResearch(BaseModel):
    """Registro de una investigación de mercado/nicho.

    Cada dato distingue entre fuente verificada, obtenida automáticamente,
    aportada por el usuario, estimación e hipótesis. No se inventan
    volúmenes de búsqueda, ventas, demanda ni estadísticas.
    """

    __tablename__ = "market_research"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    niche_category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Tipo de origen del dato
    source_type: Mapped[ResearchSourceType] = mapped_column(nullable=False, index=True)
    source_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    source_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Hallazgos estructurados
    findings: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0-1

    # Estado
    status: Mapped[ResearchStatus] = mapped_column(default=ResearchStatus.PENDING, nullable=False, index=True)

    # Métricas declaradas (nunca inventadas)
    declared_search_volume: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    declared_demand_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_by_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by: Mapped["User"] = relationship("User")
    related_opportunity_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("market_opportunities.id"), nullable=True
    )
    related_opportunity: Mapped[Optional["MarketOpportunity"]] = relationship("MarketOpportunity")
