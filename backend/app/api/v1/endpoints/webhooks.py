"""Webhook endpoints for external integrations (Pey, Affiliate networks, etc.)."""

import hmac
import hashlib
import json
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status, Header
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.database import get_db
from app.models.payment import (
    Transaction,
    TransactionStatus,
    PaymentProvider,
    WebhookEvent,
    WebhookEventStatus,
)
from app.models.user import User

router = APIRouter()
settings = get_settings()


class PeyWebhookPayload(BaseModel):
    """Pey webhook payload structure."""
    event_id: str
    event_type: str  # payment.created, payment.confirmed, payment.failed, payment.expired, payment.refunded
    timestamp: str
    data: dict


@router.post("/pey")
async def pey_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_pey_signature: Annotated[Optional[str], Header(alias="X-Pey-Signature")] = None,
    x_pey_timestamp: Annotated[Optional[str], Header(alias="X-Pey-Timestamp")] = None,
):
    """
    Receive and process Pey webhooks.

    Validates:
    - HMAC-SHA256 signature
    - Timestamp (prevent replay attacks)
    - Idempotency (event_id uniqueness)
    """
    # Get raw body for signature verification
    body = await request.body()

    # Parse JSON
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload",
        )

    event_id = payload.get("event_id")
    event_type = payload.get("event_type")
    timestamp = payload.get("timestamp")
    data = payload.get("data", {})

    if not event_id or not event_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required fields: event_id, event_type",
        )

    # Determine workspace (in real implementation, from merchant_account in payload)
    # For now, use first workspace or require header
    workspace_id = None
    result = await db.execute(
        select(User).limit(1).options(selectinload(User.workspaces))
    )
    user = result.scalar_one_or_none()
    if user and user.workspaces:
        workspace_id = user.workspaces[0].id
    else:
        # In production, extract workspace from payload or headers
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot determine workspace",
        )

    # Check idempotency - has this event been processed?
    result = await db.execute(
        select(WebhookEvent).where(
            WebhookEvent.event_id == event_id,
            WebhookEvent.workspace_id == workspace_id
        )
    )
    existing_event = result.scalar_one_or_none()
    if existing_event:
        # Already processed - return success to avoid retries
        return {"status": "already_processed", "event_id": event_id}

    # Create webhook event record
    webhook_event = WebhookEvent(
        event_id=event_id,
        event_type=event_type,
        provider=PaymentProvider.PEY,
        payload=payload,
        headers=dict(request.headers),
        signature=x_pey_signature,
        workspace_id=workspace_id,
        status=WebhookEventStatus.RECEIVED,
    )
    db.add(webhook_event)
    await db.flush()

    # Validate signature
    signature_valid = False
    if settings.PEY_WEBHOOK_SECRET and x_pey_signature:
        expected_signature = hmac.new(
            settings.PEY_WEBHOOK_SECRET.encode(),
            body,
            hashlib.sha256
        ).hexdigest()
        signature_valid = hmac.compare_digest(expected_signature, x_pey_signature)
        webhook_event.signature_valid = signature_valid

        if not signature_valid:
            webhook_event.status = WebhookEventStatus.FAILED
            webhook_event.error_message = "Invalid signature"
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook signature",
            )

    # Validate timestamp (prevent replay attacks - max 5 minutes old)
    timestamp_valid = False
    if timestamp:
        try:
            from datetime import datetime, timezone
            event_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            time_diff = abs((now - event_time).total_seconds())
            timestamp_valid = time_diff <= 300  # 5 minutes
            webhook_event.timestamp_valid = timestamp_valid

            if not timestamp_valid:
                webhook_event.status = WebhookEventStatus.FAILED
                webhook_event.error_message = "Timestamp too old or future"
                await db.commit()
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid timestamp",
                )
        except ValueError:
            webhook_event.timestamp_valid = False

    # Find related transaction
    reference = data.get("reference") or data.get("merchant_reference")
    transaction = None
    if reference:
        result = await db.execute(
            select(Transaction).where(
                Transaction.reference == reference,
                Transaction.workspace_id == workspace_id
            )
        )
        transaction = result.scalar_one_or_none()
        if transaction:
            webhook_event.transaction_id = transaction.id

    # Update webhook event status
    webhook_event.status = WebhookEventStatus.VALIDATED
    await db.commit()

    # Process event based on type (async in background)
    # For now, process synchronously
    await process_pey_event(db, webhook_event, transaction, data)

    return {"status": "processed", "event_id": event_id}


async def process_pey_event(
    db: AsyncSession,
    webhook_event: WebhookEvent,
    transaction: Optional[Transaction],
    data: dict,
):
    """Process validated Pey webhook event."""
    from datetime import datetime

    try:
        webhook_event.status = WebhookEventStatus.PROCESSING
        await db.commit()

        if not transaction:
            webhook_event.status = WebhookEventStatus.IGNORED
            webhook_event.error_message = "No matching transaction found"
            await db.commit()
            return

        event_type = webhook_event.event_type

        if event_type == "payment.confirmed":
            transaction.status = TransactionStatus.CONFIRMED
            transaction.confirmed_at = datetime.utcnow()
            transaction.external_id = data.get("transaction_id") or transaction.external_id
            transaction.provider_response = data

        elif event_type == "payment.failed":
            transaction.status = TransactionStatus.FAILED
            transaction.failed_at = datetime.utcnow()
            transaction.failure_reason = data.get("failure_reason") or data.get("error_message")
            transaction.provider_response = data

        elif event_type == "payment.expired":
            transaction.status = TransactionStatus.EXPIRED
            transaction.provider_response = data

        elif event_type == "payment.refunded":
            transaction.status = TransactionStatus.REFUNDED
            transaction.refunded_at = datetime.utcnow()
            transaction.refund_reason = data.get("refund_reason")
            transaction.provider_response = data

        elif event_type == "payment.cancelled":
            transaction.status = TransactionStatus.CANCELLED
            transaction.provider_response = data

        else:
            webhook_event.status = WebhookEventStatus.IGNORED
            webhook_event.error_message = f"Unknown event type: {event_type}"
            await db.commit()
            return

        # Mark webhook as processed
        webhook_event.status = WebhookEventStatus.PROCESSED
        webhook_event.processed_at = datetime.utcnow()
        webhook_event.transaction_id = transaction.id

        await db.commit()

    except Exception as e:
        webhook_event.status = WebhookEventStatus.FAILED
        webhook_event.error_message = str(e)
        webhook_event.retry_count += 1
        await db.commit()
        raise


@router.post("/affiliate/{network}")
async def affiliate_webhook(
    network: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Generic affiliate network webhook endpoint.

    Handles postbacks from Awin, Amazon, CJ, etc.
    """
    body = await request.body()

    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON payload",
        )

    # Log webhook for audit
    from app.models.payment import WebhookEvent, WebhookEventStatus, PaymentProvider
    from app.models.user import User

    result = await db.execute(
        select(User).limit(1).options(selectinload(User.workspaces))
    )
    user = result.scalar_one_or_none()
    workspace_id = user.workspaces[0].id if user and user.workspaces else None

    if not workspace_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot determine workspace",
        )

    webhook_event = WebhookEvent(
        event_id=f"{network}_{payload.get('click_id', 'unknown')}_{payload.get('timestamp', 'unknown')}",
        event_type=f"affiliate.{network}.conversion",
        provider=PaymentProvider.MANUAL,
        payload=payload,
        headers=dict(request.headers),
        workspace_id=workspace_id,
        status=WebhookEventStatus.RECEIVED,
    )
    db.add(webhook_event)
    await db.commit()

    # TODO: Process affiliate conversion
    # - Extract tracking_id, subid, commission amount
    # - Find or create Transaction with origin=AFFILIATE
    # - Update with commission details
    # - Trigger workflows

    return {"status": "received", "network": network}


@router.post("/test")
async def test_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Test webhook endpoint for development."""
    body = await request.body()
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        payload = {"raw": body.decode()}

    return {
        "status": "ok",
        "received": payload,
        "headers": dict(request.headers),
    }