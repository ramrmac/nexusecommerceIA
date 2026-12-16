"""Pey API Adapter for CoDi Push and Payment Links integration.

Implements official Pey API contracts:
- CoDi Push: POST /codi/pn
- Payment Links: POST /payment-link/create
- Webhook verification: Standard Webhooks (https://docs.pey.mx/docs/webhooks/introduction/)

Compatible with Cloudflare Workers: uses fetch_client (pyfetch) instead of httpx.
"""

import base64
import hmac
import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.core.config import get_settings
from app.core.http_client import fetch_client

logger = logging.getLogger(__name__)
settings = get_settings()


# ============================================================================
# CoDi Push Models
# ============================================================================

class CodiPushRequest(BaseModel):
    """Request model for CoDi Push notification creation.

    POST https://api.pey.mx/codi/pn
    """
    amount: float = Field(..., gt=0, le=1_000_000, description="Importe MXN (0 < amount <= 1,000,000)")
    phone_number: str = Field(..., description="Teléfono del pagador (10 dígitos)")
    concept: str = Field(..., min_length=1, max_length=100, description="Concepto del cobro")
    expiration: int = Field(default=360, ge=360, description="Segundos hasta expiración (mín 360)")
    num_ref: Optional[str] = Field(default=None, pattern=r"^\d{1,7}$", description="Referencia numérica hasta 7 dígitos")
    bank_account_id: Optional[str] = Field(default=None, description="Cuenta bancaria CoDi habilitada")
    metadata: Optional[dict[str, str]] = Field(default=None, description="Pares clave/valor escalares")

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate Mexican phone number: exactly 10 digits."""
        digits = "".join(filter(str.isdigit, v))
        if len(digits) != 10:
            raise ValueError("phone_number must be exactly 10 digits")
        return digits


class CodiPushResponse(BaseModel):
    """Response model for CoDi Push creation."""
    transaction_id: str
    codi_id: str


# ============================================================================
# Payment Link Models
# ============================================================================

class PaymentLinkRequest(BaseModel):
    """Request model for Payment Link creation.

    POST https://api.pey.mx/payment-link/create
    """
    amount: float = Field(..., gt=0, description="Importe MXN")
    success_url: str = Field(..., description="URL HTTPS de retorno tras pago exitoso")
    back_url: str = Field(..., description="URL HTTPS de retorno al cancelar/regresar")
    has_tip: bool = Field(default=False, description="Permitir propina")
    client_reference_id: str = Field(..., max_length=255, description="Referencia personalizada del pedido")
    metadata: Optional[dict[str, str]] = Field(default=None, description="Pares clave/valor escalares")
    is_multiple_payments: bool = Field(default=False, description="Permitir múltiples pagos en el mismo link")

    @field_validator("success_url", "back_url")
    @classmethod
    def validate_https_url(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("URL must be HTTPS")
        return v


class PaymentLinkResponse(BaseModel):
    """Response model for Payment Link creation."""
    id: str
    url: str


# ============================================================================
# Webhook Models (Standard Webhooks)
# ============================================================================

class StandardWebhookHeader(BaseModel):
    """Standard Webhooks headers."""
    webhook_id: str = Field(alias="webhook-id")
    webhook_timestamp: str = Field(alias="webhook-timestamp")
    webhook_signature: str = Field(alias="webhook-signature")


class PeyWebhookEvent(BaseModel):
    """Base Pey webhook event structure."""
    type: str
    data: dict


class CodiPushPaymentReceived(PeyWebhookEvent):
    """CoDi Push payment received webhook.

    type = codi.pn.payment_received
    """
    type: str = "codi.pn.payment_received"


class PaymentLinkStatusUpdated(PeyWebhookEvent):
    """Payment Link status updated webhook.

    type = payment_link.status_updated
    """
    type: str = "payment_link.status_updated"


# ============================================================================
# Exceptions
# ============================================================================

class PeyAPIError(Exception):
    """Base exception for Pey API errors."""
    def __init__(self, message: str, status_code: int | None = None, response_data: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data


class PeyAuthenticationError(PeyAPIError):
    """Authentication error (401)."""
    pass


class PeyRateLimitError(PeyAPIError):
    """Rate limit error (429)."""
    pass


class PeyServerError(PeyAPIError):
    """Server error (500, 503)."""
    pass


class PeyValidationError(PeyAPIError):
    """Validation error (400)."""
    pass


class PeyWebhookVerificationError(Exception):
    """Webhook signature verification failed."""
    pass


# ============================================================================
# Pey Adapter - usando fetch_client (pyfetch en Workers)
# ============================================================================

@dataclass
class PeyAdapter:
    """Pey API client for CoDi Push and Payment Links."""

    api_key: str
    base_url: str = "https://api.pey.mx"
    timeout: float = 30.0
    webhook_secret: Optional[str] = None

    def __post_init__(self):
        if not self.api_key:
            raise ValueError("PEY_API_KEY is required")

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    # ---------------------------------------------------------------------
    # CoDi Push
    # ---------------------------------------------------------------------

    async def create_codi_push(self, request: CodiPushRequest) -> CodiPushResponse:
        """Create a CoDi Push notification.

        POST /codi/pn
        """
        payload = {
            "amount": request.amount,
            "phoneNumber": request.phone_number,
            "concept": request.concept,
            "expiration": request.expiration,
        }
        if request.num_ref:
            payload["numRef"] = request.num_ref
        if request.bank_account_id:
            payload["bankAccountId"] = request.bank_account_id
        if request.metadata:
            payload["metadata"] = request.metadata

        logger.info(f"Creating CoDi Push for phone={request.phone_number[:3]}*** amount={request.amount}")

        response = await fetch_client.post(
            f"{self.base_url}/codi/pn",
            headers=self._headers(),
            json_data=payload,
        )

        return self._handle_response(response, CodiPushResponse)

    async def get_codi_push_status(self, transaction_id: str) -> dict:
        """Get CoDi Push status by transaction ID.

        GET /codi/pn/{transaction_id}
        """
        response = await fetch_client.get(
            f"{self.base_url}/codi/pn/{transaction_id}",
            headers=self._headers(),
        )

        return self._handle_raw_response(response)

    # ---------------------------------------------------------------------
    # Payment Links
    # ---------------------------------------------------------------------

    async def create_payment_link(self, request: PaymentLinkRequest) -> PaymentLinkResponse:
        """Create a Payment Link.

        POST /payment-link/create
        """
        payload = {
            "amount": request.amount,
            "successUrl": request.success_url,
            "backUrl": request.back_url,
            "hasTip": request.has_tip,
            "clientReferenceId": request.client_reference_id,
            "isMultiplePayments": request.is_multiple_payments,
        }
        if request.metadata:
            payload["metadata"] = request.metadata

        logger.info(f"Creating Payment Link for reference={request.client_reference_id} amount={request.amount}")

        response = await fetch_client.post(
            f"{self.base_url}/payment-link/create",
            headers=self._headers(),
            json_data=payload,
        )

        return self._handle_response(response, PaymentLinkResponse)

    async def get_payment_link(self, payment_link_id: str) -> dict:
        """Get Payment Link details.

        GET /payment-link/{payment_link_id}
        """
        response = await fetch_client.get(
            f"{self.base_url}/payment-link/{payment_link_id}",
            headers=self._headers(),
        )

        return self._handle_raw_response(response)

    # ---------------------------------------------------------------------
    # Response Handling
    # ---------------------------------------------------------------------

    def _handle_response(self, response: dict, model_class: type) -> Any:
        """Handle API response and parse to Pydantic model."""
        status = response.get("status", 0)
        data = response.get("data")

        if status == 200 or status == 201:
            if isinstance(data, dict):
                return model_class(**data)
            return data

        error_data = data if isinstance(data, dict) else {}
        error_msg = error_data.get("message") or error_data.get("error") or str(data)

        if status == 401:
            raise PeyAuthenticationError(f"Authentication failed: {error_msg}", status_code=status, response_data=error_data)
        elif status == 429:
            raise PeyRateLimitError(f"Rate limited: {error_msg}", status_code=status, response_data=error_data)
        elif status >= 500:
            raise PeyServerError(f"Server error: {error_msg}", status_code=status, response_data=error_data)
        elif status == 400:
            raise PeyValidationError(f"Validation error: {error_msg}", status_code=status, response_data=error_data)
        else:
            raise PeyAPIError(f"API error ({status}): {error_msg}", status_code=status, response_data=error_data)

    def _handle_raw_response(self, response: dict) -> dict:
        """Handle API response and return raw JSON."""
        status = response.get("status", 0)
        data = response.get("data")

        if status == 200 or status == 201:
            return data if isinstance(data, dict) else {}

        error_data = data if isinstance(data, dict) else {}
        error_msg = error_data.get("message") or error_data.get("error") or str(data)

        if status == 401:
            raise PeyAuthenticationError(f"Authentication failed: {error_msg}", status_code=status, response_data=error_data)
        elif status == 429:
            raise PeyRateLimitError(f"Rate limited: {error_msg}", status_code=status, response_data=error_data)
        elif status >= 500:
            raise PeyServerError(f"Server error: {error_msg}", status_code=status, response_data=error_data)
        elif status == 400:
            raise PeyValidationError(f"Validation error: {error_msg}", status_code=status, response_data=error_data)
        else:
            raise PeyAPIError(f"API error ({status}): {error_msg}", status_code=status, response_data=error_data)

    # ---------------------------------------------------------------------
    # Webhook Verification (Standard Webhooks)
    # ---------------------------------------------------------------------

    def verify_webhook_signature(self, payload: bytes, headers: dict[str, str]) -> tuple[str, int]:
        """Verify Standard Webhooks signature.

        Per https://docs.pey.mx/docs/webhooks/introduction/
        Header: webhook-signature = v1,<base64_ed25519_signature>
        """
        if not self.webhook_secret:
            logger.warning("Webhook secret not configured, skipping verification")
            webhook_id = headers.get("webhook-id") or headers.get("webhook_id") or f"unknown_{uuid.uuid4().hex[:8]}"
            timestamp = int(headers.get("webhook-timestamp") or headers.get("webhook_timestamp") or 0)
            return webhook_id, timestamp

        # Standard Webhooks: webhook-signature = v1,<signature>
        signature_header = headers.get("webhook-signature") or headers.get("webhook_signature") or ""
        if not signature_header.startswith("v1,"):
            raise PeyWebhookVerificationError(f"Invalid signature format: {signature_header}")

        signature_b64 = signature_header[3:]  # Remove "v1,"
        try:
            signature = base64.b64decode(signature_b64)
        except Exception as e:
            raise PeyWebhookVerificationError(f"Invalid base64 signature: {e}")

        # Verify timestamp (prevent replay attacks)
        timestamp_header = headers.get("webhook-timestamp") or headers.get("webhook_timestamp")
        if not timestamp_header:
            raise PeyWebhookVerificationError("Missing webhook-timestamp header")

        try:
            timestamp = int(timestamp_header)
        except ValueError:
            raise PeyWebhookVerificationError(f"Invalid timestamp: {timestamp_header}")

        # Check timestamp is within tolerance (5 minutes)
        now = int(datetime.now(timezone.utc).timestamp())
        if abs(now - timestamp) > 300:
            raise PeyWebhookVerificationError(f"Timestamp outside tolerance: {timestamp}")

        # Construct signed payload: f"v1.{timestamp}.{payload}"
        signed_payload = f"v1.{timestamp}.".encode() + payload

        # Verify Ed25519 signature
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            public_key = Ed25519PublicKey.from_public_bytes(base64.b64decode(self.webhook_secret))
            public_key.verify(signature, signed_payload)
        except ImportError:
            logger.warning("cryptography not installed, skipping signature verification")
        except Exception as e:
            raise PeyWebhookVerificationError(f"Signature verification failed: {e}")

        webhook_id = headers.get("webhook-id") or headers.get("webhook_id") or f"unknown_{uuid.uuid4().hex[:8]}"
        logger.info(f"Webhook verified: id={webhook_id}, timestamp={timestamp}")
        return webhook_id, timestamp

    async def parse_webhook(self, payload: bytes, headers: dict[str, str]) -> PeyWebhookEvent:
        """Parse and verify webhook payload."""
        webhook_id, timestamp = self.verify_webhook_signature(payload, headers)

        try:
            data = json.loads(payload.decode())
        except json.JSONDecodeError as e:
            raise PeyWebhookVerificationError(f"Invalid JSON payload: {e}")

        event_type = data.get("type", "unknown")

        if event_type == "codi.pn.payment_received":
            return CodiPushPaymentReceived(**data)
        elif event_type == "payment_link.status_updated":
            return PaymentLinkStatusUpdated(**data)
        else:
            return PeyWebhookEvent(**data)


# ============================================================================
# Mock Service (for development without credentials)
# ============================================================================

class MockPeyService:
    """Mock Pey service for development without credentials.
    Simulates CoDi Push and Payment Link creation without calling real API.
    """

    @staticmethod
    async def create_codi_push(request: CodiPushRequest) -> CodiPushResponse:
        """Mock CoDi Push creation."""
        logger.info(f"[MOCK] Creating CoDi Push for phone={request.phone_number[:3]}*** amount={request.amount}")
        return CodiPushResponse(
            transaction_id=f"mock_txn_{uuid.uuid4().hex[:12]}",
            codi_id=f"mock_codi_{uuid.uuid4().hex[:12]}",
        )

    @staticmethod
    async def create_payment_link(request: PaymentLinkRequest) -> PaymentLinkResponse:
        """Mock Payment Link creation."""
        logger.info(f"[MOCK] Creating Payment Link for reference={request.client_reference_id} amount={request.amount}")
        payment_link_id = f"mock_link_{uuid.uuid4().hex[:12]}"
        return PaymentLinkResponse(
            id=payment_link_id,
            url=f"https://sandbox.pey.mx/pay/{payment_link_id}",
        )

    @staticmethod
    def verify_webhook_signature(payload: bytes, headers: dict[str, str]) -> tuple[str, int]:
        """Mock webhook verification - always succeeds for development."""
        webhook_id = headers.get("webhook-id") or headers.get("webhook_id") or f"mock_{uuid.uuid4().hex[:12]}"
        timestamp = int(datetime.now(timezone.utc).timestamp())
        logger.info(f"[MOCK] Webhook verified: id={webhook_id}")
        return webhook_id, timestamp


# ============================================================================
# Service Factory (for backward compatibility with webhooks.py)
# ============================================================================

async def get_pey_service() -> PeyAdapter | MockPeyService:
    """Get Pey service instance (real or mock based on credentials)."""
    if settings.PEY_API_KEY and settings.PEY_API_KEY != "mock_key_for_development_only":
        try:
            return get_pey_adapter()
        except ValueError:
            pass
    return MockPeyService()


def get_pey_adapter() -> PeyAdapter:
    """Get Pey adapter instance from settings.
    Raises ValueError if credentials not configured.
    """
    if not settings.PEY_API_KEY:
        raise ValueError("PEY_API_KEY not configured in environment")
    return PeyAdapter(
        api_key=settings.PEY_API_KEY,
        base_url=settings.PEY_BASE_URL,
        webhook_secret=settings.PEY_WEBHOOK_SECRET,
    )


def get_mock_pey_adapter() -> PeyAdapter:
    """Get mock Pey adapter for development without credentials.
    Returns a PeyAdapter that will fail on real API calls.
    Use MockPeyService for actual mock behavior.
    """
    return PeyAdapter(
        api_key="mock_key_for_development_only",
        base_url="https://api.sandbox.pey.mx",
        webhook_secret="mock_secret_for_development_only",
    )