"""Payment and transaction models for Pey/CoDi integration."""

import enum
import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Text, ForeignKey, Integer, Float, JSON, Index, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.payment import Transaction, WebhookEvent


class TransactionOrigin(str, enum.Enum):
    """Origin of the transaction."""

    AFFILIATE = "affiliate"  # Conversion via affiliate link
    DIRECT_SALE = "direct_sale"  # Direct Pey/CoDi payment
    MANUAL = "manual"  # Manually recorded


class TransactionStatus(str, enum.Enum):
    """Transaction status lifecycle."""

    PENDING = "pending"  # Created, waiting for payment
    PROCESSING = "processing"  # Payment initiated
    CONFIRMED = "confirmed"  # Payment confirmed by provider
    FAILED = "failed"  # Payment failed
    EXPIRED = "expired"  # Payment request expired
    REFUNDED = "refunded"  # Refunded
    DISPUTED = "disputed"  # Under dispute
    CANCELLED = "cancelled"  # Cancelled by user/merchant


class PaymentProvider(str, enum.Enum):
    """Payment provider."""

    PEY = "pey"
    CODI = "codi"
    STRIPE = "stripe"
    MERCADO_PAGO = "mercado_pago"
    PAYPAL = "paypal"
    MANUAL = "manual"


class PaymentMethod(str, enum.Enum):
    """Payment method type for Pey integration."""

    CODI_PUSH = "codi_push"  # CoDi Push notification
    PAYMENT_LINK = "payment_link"  # Pey Payment Link
    CODI_QR = "codi_qr"  # Legacy CoDi QR (NEXUS-PAY-002)
    CARD = "card"
    OTHER = "other"


class Transaction(BaseModel):
    """Unified transaction model for both affiliate and direct payments."""

    __tablename__ = "transactions"

    # Core identification
    reference: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # Provider's transaction ID

    # Amounts
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="MXN", nullable=False)
    net_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # After fees
    fee_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fee_percentage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Origin & type
    origin: Mapped[TransactionOrigin] = mapped_column(default=TransactionOrigin.DIRECT_SALE, nullable=False)
    provider: Mapped[PaymentProvider] = mapped_column(default=PaymentProvider.PEY, nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(default=TransactionStatus.PENDING, nullable=False, index=True)

    # Payment details
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # codi_qr, codi_link, card, etc.
    qr_code_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    qr_code_data: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Raw QR payload
    payment_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Customer info (minimal for compliance)
    customer_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    customer_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    customer_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Merchant/Business info
    merchant_account: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    merchant_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Affiliate tracking (for affiliate origin)
    affiliate_network: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    affiliate_product_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tracking_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    subid: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Status timestamps
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    failed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    failure_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    refunded_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    refund_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Idempotency & reconciliation
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(100), unique=True, nullable=True, index=True)
    reconciliation_status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    reconciliation_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("reconciliations.id"), nullable=True)

    # Provider raw response
    provider_response: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    provider_metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Pey-specific fields (NEXUS-PAY-003)
    provider_transaction_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # Pey transactionId
    provider_payment_link_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # Pey paymentLinkId
    provider_codi_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # Pey codiId
    client_reference_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)  # clientReferenceId
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Mock vs real integration

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")

    # Indexes for common queries
    __table_args__ = (
        Index("ix_transactions_workspace_status", "workspace_id", "status"),
        Index("ix_transactions_workspace_origin", "workspace_id", "origin"),
        Index("ix_transactions_reference_provider", "reference", "provider"),
    )


class WebhookEventStatus(str, enum.Enum):
    """Webhook processing status."""

    RECEIVED = "received"
    VALIDATED = "validated"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    DUPLICATE = "duplicate"
    IGNORED = "ignored"


class WebhookEvent(BaseModel):
    """Webhook event log for audit and debugging."""

    __tablename__ = "webhook_events"

    event_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    provider: Mapped[PaymentProvider] = mapped_column(default=PaymentProvider.PEY, nullable=False)

    # Payload
    payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    headers: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Validation
    signature: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    signature_valid: Mapped[Optional[bool]] = mapped_column(nullable=True)
    timestamp_valid: Mapped[Optional[bool]] = mapped_column(nullable=True)

    # Processing
    status: Mapped[WebhookEventStatus] = mapped_column(default=WebhookEventStatus.RECEIVED, nullable=False, index=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(Integer, default=3, nullable=False)

    # Related transaction
    transaction_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    transaction: Mapped[Optional["Transaction"]] = relationship("Transaction")

    # Timestamps
    received_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)
    processed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")

    __table_args__ = (
        Index("ix_webhook_events_workspace_status", "workspace_id", "status"),
        Index("ix_webhook_events_provider_type", "provider", "event_type"),
    )


class ReconciliationStatus(str, enum.Enum):
    """Reconciliation status."""

    PENDING = "pending"
    MATCHED = "matched"
    PARTIAL = "partial"
    MISMATCH = "mismatch"
    MANUAL_REVIEW = "manual_review"
    RESOLVED = "resolved"


class Reconciliation(BaseModel):
    """Reconciliation record matching internal transactions with provider records."""

    __tablename__ = "reconciliations"

    # Matching
    internal_transaction_id: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    external_transaction_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Amounts
    internal_amount: Mapped[float] = mapped_column(Float, nullable=False)
    external_amount: Mapped[float] = mapped_column(Float, nullable=False)
    difference: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Status
    status: Mapped[ReconciliationStatus] = mapped_column(default=ReconciliationStatus.PENDING, nullable=False)
    match_type: Mapped[str] = mapped_column(String(50), nullable=False)  # exact, fuzzy, manual
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 0-1

    # Resolution
    resolved_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)
    resolved_by: Mapped[Optional[uuid.UUID]] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Provider details
    provider: Mapped[PaymentProvider] = mapped_column(default=PaymentProvider.PEY, nullable=False)
    provider_batch_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    provider_settlement_date: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Metadata
    meta: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    workspace_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    workspace: Mapped["Workspace"] = relationship("Workspace")
    internal_transaction: Mapped[Optional["Transaction"]] = relationship(
        "Transaction", foreign_keys=[internal_transaction_id]
    )