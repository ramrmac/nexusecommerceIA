"""Payments and Pey/CoDi integration endpoints."""

from datetime import datetime, timedelta, timezone
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from pydantic import BaseModel, EmailStr, HttpUrl
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.payment import (
    Transaction,
    TransactionOrigin,
    TransactionStatus,
    PaymentProvider,
    WebhookEvent,
    WebhookEventStatus,
    Reconciliation,
    ReconciliationStatus,
)
from app.models.user import User
from app.api.v1.endpoints.auth import get_current_user, require_not_demo

router = APIRouter()


# Schemas
class PaymentRequestCreate(BaseModel):
    amount: float
    currency: str = "MXN"
    origin: TransactionOrigin = TransactionOrigin.DIRECT_SALE
    provider: PaymentProvider = PaymentProvider.PEY
    payment_method: str | None = "codi_qr"
    customer_email: EmailStr | None = None
    customer_phone: str | None = None
    customer_name: str | None = None
    merchant_account: str | None = None
    merchant_name: str | None = None
    affiliate_network: str | None = None
    affiliate_product_id: str | None = None
    tracking_id: str | None = None
    subid: str | None = None
    expires_in_minutes: int = 30
    idempotency_key: str | None = None


class PaymentRequestResponse(BaseModel):
    id: str
    reference: str
    external_id: str | None
    amount: float
    currency: str
    status: str
    payment_method: str | None
    qr_code_url: str | None
    qr_code_data: str | None
    payment_url: str | None
    expires_at: str | None
    created_at: str
    updated_at: str
    is_simulated: bool = False

    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    id: str
    reference: str
    external_id: str | None
    amount: float
    currency: str
    net_amount: float | None
    fee_amount: float | None
    fee_percentage: float | None
    origin: str
    provider: str
    status: str
    payment_method: str | None
    qr_code_url: str | None
    qr_code_data: str | None
    payment_url: str | None
    expires_at: str | None
    customer_email: str | None
    customer_phone: str | None
    customer_name: str | None
    merchant_account: str | None
    merchant_name: str | None
    affiliate_network: str | None
    affiliate_product_id: str | None
    tracking_id: str | None
    subid: str | None
    confirmed_at: str | None
    failed_at: str | None
    failure_reason: str | None
    refunded_at: str | None
    refund_reason: str | None
    idempotency_key: str | None
    reconciliation_status: str
    reconciliation_id: str | None
    provider_response: dict
    provider_metadata: dict
    created_at: str
    updated_at: str
    is_simulated: bool = False

    class Config:
        from_attributes = True


class PaginatedTransactions(BaseModel):
    items: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class WebhookEventResponse(BaseModel):
    id: str
    event_id: str
    event_type: str
    provider: str
    payload: dict
    headers: dict
    signature: str | None
    signature_valid: bool | None
    timestamp_valid: bool | None
    status: str
    error_message: str | None
    retry_count: int
    transaction_id: str | None
    received_at: str
    processed_at: str | None

    class Config:
        from_attributes = True


class ReconciliationResponse(BaseModel):
    id: str
    internal_transaction_id: str | None
    external_transaction_id: str | None
    internal_amount: float
    external_amount: float
    difference: float
    status: str
    match_type: str
    confidence: float
    resolved_at: str | None
    resolved_by: str | None
    resolution_notes: str | None
    provider: str
    provider_batch_id: str | None
    provider_settlement_date: str | None
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Mock Pey Service (replace with real integration when credentials available)
class MockPeyService:
    """Mock Pey service for development without credentials."""

    @staticmethod
    async def create_payment(
        amount: float,
        currency: str,
        reference: str,
        expires_in_minutes: int = 30,
    ) -> dict:
        """Mock create payment - returns fake QR code."""
        import uuid
        from datetime import datetime, timedelta, timezone

        # In real implementation, call Pey API
        return {
            "external_id": f"pey_{uuid.uuid4().hex[:12]}",
            "qr_code_url": f"https://api.sandbox.pey.mx/qr/{reference}",
            "qr_code_data": f"codi://pay?amount={amount}&currency={currency}&reference={reference}",
            "payment_url": f"https://sandbox.pey.mx/pay/{reference}",
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)).isoformat(),
        }

    @staticmethod
    async def get_payment_status(external_id: str) -> dict:
        """Mock get payment status.

        Devuelve un estado estable ("pending") para evitar que una consulta
        GET confirme aleatoriamente un pago sin una transacción real de Pey.
        """
        return {
            "status": "pending",
            "confirmed_at": None,
            "failure_reason": None,
        }

    @staticmethod
    def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
        """Mock verify webhook signature."""
        import hmac
        import hashlib
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)


async def get_pey_service():
    """Get Pey service instance."""
    # TODO: Replace with real Pey client when credentials available
    return MockPeyService()


@router.post("/cobros", response_model=PaymentRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_cobro(
    payment_data: PaymentRequestCreate,
    current_user: User = Depends(require_not_demo),
    db: AsyncSession = Depends(get_db),
):
    """Create a new payment request (cobro) via Pey/CoDi."""
    from uuid import uuid4
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    # Generate reference
    reference = f"NEX-{uuid4().hex[:12].upper()}"

    # Check idempotency
    if payment_data.idempotency_key:
        result = await db.execute(
            select(Transaction).where(
                Transaction.idempotency_key == payment_data.idempotency_key,
                Transaction.workspace_id == workspace_id
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return PaymentRequestResponse(
                id=str(existing.id),
                reference=existing.reference,
                external_id=existing.external_id,
                amount=existing.amount,
                currency=existing.currency,
                status=existing.status.value,
                payment_method=existing.payment_method,
                qr_code_url=existing.qr_code_url,
                qr_code_data=existing.qr_code_data,
                payment_url=existing.payment_url,
                expires_at=existing.expires_at.isoformat() if existing.expires_at else None,
                created_at=existing.created_at.isoformat(),
                updated_at=existing.updated_at.isoformat(),
            )

    # Create transaction record
    transaction = Transaction(
        reference=reference,
        amount=payment_data.amount,
        currency=payment_data.currency,
        origin=payment_data.origin,
        provider=payment_data.provider,
        payment_method=payment_data.payment_method,
        customer_email=payment_data.customer_email,
        customer_phone=payment_data.customer_phone,
        customer_name=payment_data.customer_name,
        merchant_account=payment_data.merchant_account,
        merchant_name=payment_data.merchant_name,
        affiliate_network=payment_data.affiliate_network,
        affiliate_product_id=payment_data.affiliate_product_id,
        tracking_id=payment_data.tracking_id,
        subid=payment_data.subid,
        idempotency_key=payment_data.idempotency_key,
        workspace_id=workspace_id,
        is_simulated=True,
    )
    db.add(transaction)
    await db.flush()

    # Call Pey API (mock for now)
    pey_service = await get_pey_service()
    pey_response = await pey_service.create_payment(
        amount=payment_data.amount,
        currency=payment_data.currency,
        reference=reference,
        expires_in_minutes=payment_data.expires_in_minutes,
    )

    # Update transaction with Pey response
    transaction.external_id = pey_response["external_id"]
    transaction.qr_code_url = pey_response["qr_code_url"]
    transaction.qr_code_data = pey_response["qr_code_data"]
    transaction.payment_url = pey_response["payment_url"]
    transaction.expires_at = datetime.fromisoformat(pey_response["expires_at"].replace("Z", "+00:00"))
    transaction.provider_response = pey_response

    await db.commit()
    await db.refresh(transaction)

    return PaymentRequestResponse(
        id=str(transaction.id),
        reference=transaction.reference,
        external_id=transaction.external_id,
        amount=transaction.amount,
        currency=transaction.currency,
        status=transaction.status.value,
        payment_method=transaction.payment_method,
        qr_code_url=transaction.qr_code_url,
        qr_code_data=transaction.qr_code_data,
        payment_url=transaction.payment_url,
        expires_at=transaction.expires_at.isoformat() if transaction.expires_at else None,
        created_at=transaction.created_at.isoformat(),
        updated_at=transaction.updated_at.isoformat(),
        is_simulated=transaction.is_simulated,
    )


@router.get("/cobros/{reference}", response_model=TransactionResponse)
async def get_cobro_status(
    reference: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get payment status by reference."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    result = await db.execute(
        select(Transaction).where(
            Transaction.reference == reference,
            Transaction.workspace_id == workspace_id
        )
    )
    transaction = result.scalar_one_or_none()
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found",
        )

    # Optionally sync with Pey
    if transaction.external_id and transaction.status in [TransactionStatus.PENDING, TransactionStatus.PROCESSING]:
        pey_service = await get_pey_service()
        pey_status = await pey_service.get_payment_status(transaction.external_id)

        # Update if status changed
        new_status = TransactionStatus(pey_status["status"])
        if new_status != transaction.status:
            transaction.status = new_status
            if new_status == TransactionStatus.CONFIRMED:
                transaction.confirmed_at = datetime.utcnow()
            elif new_status == TransactionStatus.FAILED:
                transaction.failed_at = datetime.utcnow()
                transaction.failure_reason = pey_status.get("failure_reason")
            await db.commit()
            await db.refresh(transaction)

    return TransactionResponse(
        id=str(transaction.id),
        reference=transaction.reference,
        external_id=transaction.external_id,
        amount=transaction.amount,
        currency=transaction.currency,
        net_amount=transaction.net_amount,
        fee_amount=transaction.fee_amount,
        fee_percentage=transaction.fee_percentage,
        origin=transaction.origin.value,
        provider=transaction.provider.value,
        status=transaction.status.value,
        payment_method=transaction.payment_method,
        qr_code_url=transaction.qr_code_url,
        qr_code_data=transaction.qr_code_data,
        payment_url=transaction.payment_url,
        expires_at=transaction.expires_at.isoformat() if transaction.expires_at else None,
        customer_email=transaction.customer_email,
        customer_phone=transaction.customer_phone,
        customer_name=transaction.customer_name,
        merchant_account=transaction.merchant_account,
        merchant_name=transaction.merchant_name,
        affiliate_network=transaction.affiliate_network,
        affiliate_product_id=transaction.affiliate_product_id,
        tracking_id=transaction.tracking_id,
        subid=transaction.subid,
        confirmed_at=transaction.confirmed_at.isoformat() if transaction.confirmed_at else None,
        failed_at=transaction.failed_at.isoformat() if transaction.failed_at else None,
        failure_reason=transaction.failure_reason,
        refunded_at=transaction.refunded_at.isoformat() if transaction.refunded_at else None,
        refund_reason=transaction.refund_reason,
        idempotency_key=transaction.idempotency_key,
        reconciliation_status=transaction.reconciliation_status,
        reconciliation_id=str(transaction.reconciliation_id) if transaction.reconciliation_id else None,
        provider_response=transaction.provider_response,
        provider_metadata=transaction.provider_metadata,
        created_at=transaction.created_at.isoformat(),
        updated_at=transaction.updated_at.isoformat(),
        is_simulated=transaction.is_simulated,
    )


@router.get("/transactions", response_model=PaginatedTransactions)
async def list_transactions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    provider: PaymentProvider | None = Query(None),
    status: TransactionStatus | None = Query(None),
    origin: TransactionOrigin | None = Query(None),
):
    """List transactions."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must belong to a workspace",
        )

    query = select(Transaction).where(Transaction.workspace_id == workspace_id)

    if provider:
        query = query.where(Transaction.provider == provider)
    if status:
        query = query.where(Transaction.status == status)
    if origin:
        query = query.where(Transaction.origin == origin)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size).order_by(Transaction.created_at.desc())
    result = await db.execute(query)
    transactions = result.scalars().all()

    return PaginatedTransactions(
        items=[
            TransactionResponse(
                id=str(t.id),
                reference=t.reference,
                external_id=t.external_id,
                amount=t.amount,
                currency=t.currency,
                net_amount=t.net_amount,
                fee_amount=t.fee_amount,
                fee_percentage=t.fee_percentage,
                origin=t.origin.value,
                provider=t.provider.value,
                status=t.status.value,
                payment_method=t.payment_method,
                qr_code_url=t.qr_code_url,
                qr_code_data=t.qr_code_data,
                payment_url=t.payment_url,
                expires_at=t.expires_at.isoformat() if t.expires_at else None,
                customer_email=t.customer_email,
                customer_phone=t.customer_phone,
                customer_name=t.customer_name,
                merchant_account=t.merchant_account,
                merchant_name=t.merchant_name,
                affiliate_network=t.affiliate_network,
                affiliate_product_id=t.affiliate_product_id,
                tracking_id=t.tracking_id,
                subid=t.subid,
                confirmed_at=t.confirmed_at.isoformat() if t.confirmed_at else None,
                failed_at=t.failed_at.isoformat() if t.failed_at else None,
                failure_reason=t.failure_reason,
                refunded_at=t.refunded_at.isoformat() if t.refunded_at else None,
                refund_reason=t.refund_reason,
                idempotency_key=t.idempotency_key,
                reconciliation_status=t.reconciliation_status,
                reconciliation_id=str(t.reconciliation_id) if t.reconciliation_id else None,
                provider_response=t.provider_response,
                provider_metadata=t.provider_metadata,
                created_at=t.created_at.isoformat(),
                updated_at=t.updated_at.isoformat(),
                is_simulated=t.is_simulated,
            )
            for t in transactions
        ],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/webhooks", response_model=List[WebhookEventResponse])
async def list_webhook_events(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    status: WebhookEventStatus | None = Query(None),
    provider: PaymentProvider | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
):
    """List webhook events."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    query = select(WebhookEvent).where(WebhookEvent.workspace_id == workspace_id)

    if status:
        query = query.where(WebhookEvent.status == status)
    if provider:
        query = query.where(WebhookEvent.provider == provider)

    query = query.order_by(WebhookEvent.received_at.desc()).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()

    return [
        WebhookEventResponse(
            id=str(e.id),
            event_id=e.event_id,
            event_type=e.event_type,
            provider=e.provider.value,
            payload=e.payload,
            headers=e.headers,
            signature=e.signature,
            signature_valid=e.signature_valid,
            timestamp_valid=e.timestamp_valid,
            status=e.status.value,
            error_message=e.error_message,
            retry_count=e.retry_count,
            transaction_id=str(e.transaction_id) if e.transaction_id else None,
            received_at=e.received_at.isoformat(),
            processed_at=e.processed_at.isoformat() if e.processed_at else None,
        )
        for e in events
    ]


@router.get("/reconciliations", response_model=List[ReconciliationResponse])
async def list_reconciliations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    status: ReconciliationStatus | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
):
    """List reconciliation records."""
    workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
    query = select(Reconciliation).where(Reconciliation.workspace_id == workspace_id)

    if status:
        query = query.where(Reconciliation.status == status)

    query = query.order_by(Reconciliation.created_at.desc()).limit(limit)
    result = await db.execute(query)
    reconciliations = result.scalars().all()

    return [
        ReconciliationResponse(
            id=str(r.id),
            internal_transaction_id=str(r.internal_transaction_id) if r.internal_transaction_id else None,
            external_transaction_id=r.external_transaction_id,
            internal_amount=r.internal_amount,
            external_amount=r.external_amount,
            difference=r.difference,
            status=r.status.value,
            match_type=r.match_type,
            confidence=r.confidence,
            resolved_at=r.resolved_at.isoformat() if r.resolved_at else None,
            resolved_by=str(r.resolved_by) if r.resolved_by else None,
            resolution_notes=r.resolution_notes,
            provider=r.provider.value,
            provider_batch_id=r.provider_batch_id,
            provider_settlement_date=r.provider_settlement_date.isoformat() if r.provider_settlement_date else None,
            metadata=r.metadata,
            created_at=r.created_at.isoformat(),
            updated_at=r.updated_at.isoformat(),
        )
        for r in reconciliations
    ]