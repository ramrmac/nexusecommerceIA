"""Modelos de ofertas y conversiones (NEXUS-005 Fase C)."""

import enum
import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, DateTime, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel


class OfferStatus(str, enum.Enum):
    """Estado de una oferta."""

    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class OfferType(str, enum.Enum):
    """Tipo de oferta."""

    AFFILIATE = "affiliate"   # Circuito afiliados: dirige a comerciante externo
    DIRECT = "direct"         # Circuito comercio directo: producto propio


class ConversionStatus(str, enum.Enum):
    """Estado de verificación de una conversión."""

    PENDING = "pending"       # Pendiente de verificación
    VERIFIED = "verified"     # Verificada con evidencia de la red
    REJECTED = "rejected"     # Rechazada (sin evidencia)
    EXPIRED = "expired"       # Expirada sin conversión


class Offer(BaseModel):
    """Oferta comercial asociada a uno o más productos.

    Diferencia entre circuito afiliados (Nexus dirige a comerciante externo)
    y circuito comercio directo (producto propio).
    """

    __tablename__ = "offers"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    offer_type: Mapped[OfferType] = mapped_column(Enum(OfferType), nullable=False, index=True)
    status: Mapped[OfferStatus] = mapped_column(Enum(OfferStatus), default=OfferStatus.DRAFT, nullable=False, index=True)

    # Producto asociado
    product_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("products.id"), nullable=True
    )
    product: Mapped[Optional["Product"]] = relationship("Product")

    # Enlaces
    destination_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)  # Enlace de destino
    affiliate_link: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)   # Enlace de afiliado

    # Comisión
    commission_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # %
    commission_type: Mapped[str] = mapped_column(String(50), default="percentage", nullable=False)
    commission_fixed: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Restricciones
    allowed_countries: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    restricted_countries: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Métricas
    clicks_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    conversions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    revenue_generated: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    commissions_verified: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False
    )
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    created_by: Mapped["User"] = relationship("User")
    campaign_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=True
    )
    campaign: Mapped[Optional["Campaign"]] = relationship("Campaign", back_populates="offers")
    conversions: Mapped[List["Conversion"]] = relationship("Conversion", back_populates="offer")


class Conversion(BaseModel):
    """Conversión verificada o pendiente.

    Las conversiones no se inferen únicamente por visitas o clics.
    Cada conversión debe tener su fuente y estado de verificación.
    """

    __tablename__ = "conversions"

    offer_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("offers.id"), nullable=False
    )
    offer: Mapped["Offer"] = relationship("Offer", back_populates="conversions")

    # Identificación externa (clic de referencia, ID de transacción de la red, etc.)
    reference_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    external_transaction_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Monto y comisión
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)
    commission_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    commission_verified: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Estado de verificación
    status: Mapped[ConversionStatus] = mapped_column(
        default=ConversionStatus.PENDING, nullable=False, index=True
    )
    verification_source: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # red afiliada, API, manual
    verification_evidence: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Cliente (opcional, si hay lead asociado)
    lead_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True
    )
    lead: Mapped[Optional["Lead"]] = relationship("Lead")

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False
    )
    workspace: Mapped["Workspace"] = relationship("Workspace")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
