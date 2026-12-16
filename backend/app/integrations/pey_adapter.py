"""Pey API Adapter for CoDi Push and Payment Links integration.

Implements official Pey API contracts:
- CoDi Push: POST /codi/pn
- Payment Links: POST /payment-link/create
- Webhook verification: Standard Webhooks (https://docs.pey.mx/docs/webhooks/introduction/)
"""

import hmac
import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import httpx
from pydantic import BaseModel, Field, field_validator

from app.core.config import get_settings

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
# Pey Adapter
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
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
            )
        return self._client

    async def close(self):
        """Close HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    # ---------------------------------------------------------------------
    # CoDi Push
    # ---------------------------------------------------------------------

    async def create_codi_push(self, request: CodiPushRequest) -> CodiPushResponse:
        """Create a CoDi Push notification.

        POST /codi/pn
        """
        client = await self._get_client()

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

        try:
            response = await client.post("/codi/pn", json=payload)
        except httpx.TimeoutException as e:
            logger.error(f"Pey API timeout: {e}")
            raise PeyServerError("Pey API timeout", status_code=504) from e
        except httpx.RequestError as e:
            logger.error(f"Pey API request error: {e}")
            raise PeyServerError(f"Pey API request failed: {e}", status_code=503) from e

        return self._handle_response(response, CodiPushResponse)

    async def get_codi_push_status(self, transaction_id: str) -> dict:
        """Get CoDi Push status by transaction ID.

        GET /codi/pn/{transaction_id}
        """
        client = await self._get_client()

        try:
            response = await client.get(f"/codi/pn/{transaction_id}")
        except httpx.RequestError as e:
            logger.error(f"Pey API request error: {e}")
            raise PeyServerError(f"Pey API request failed: {e}", status_code=503) from e

        return self._handle_raw_response(response)

    # ---------------------------------------------------------------------
    # Payment Links
    # ---------------------------------------------------------------------

    async def create_payment_link(self, request: PaymentLinkRequest) -> PaymentLinkResponse:
        """Create a Payment Link.

        POST /payment-link/create
        """
        client = await self._get_client()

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

        try:
            response = await client.post("/payment-link/create", json=payload)
        except httpx.TimeoutException as e:
            logger.error(f"Pey API timeout: {e}")
            raise PeyServerError("Pey API timeout", status_code=504) from e
        except httpx.RequestError as e:
            logger.error(f"Pey API request error: {e}")
            raise PeyServerError(f"Pey API request failed: {e}", status_code=503) from e

        return self._handle_response(response, PaymentLinkResponse)

    async def get_payment_link(self, payment_link_id: str) -> dict:
        """Get Payment Link details.

        GET /payment-link/{payment_link_id}
        """
        client = await self._get_client()

        try:
            response = await client.get(f"/payment-link/{payment_link_id}")
        except httpx.RequestError as e:
            logger.error(f"Pey API request error: {e}")
            raise PeyServerError(f"Pey API request failed: {e}", status_code=503) from e

        return self._handle_raw_response(response)

    # ---------------------------------------------------------------------
    # Webhook Verification (Standard Webhooks)
    # ---------------------------------------------------------------------

    def verify_webhook_signature(
        self,
        payload: bytes,
        headers: dict[str, str],
    ) -> tuple[str, int]:
        """Verify Standard Webhooks signature.

        Returns (webhook_id, timestamp) if valid.
        Raises PeyWebhookVerificationError if invalid.

        Reference: https://docs.pey.mx/docs/webhooks/introduction/
        """
        if not self.webhook_secret:
            raise PeyWebhookVerificationError("Webhook secret not configured")

        # Extract Standard Webhooks headers
        webhook_id = headers.get("webhook-id")
        webhook_timestamp = headers.get("webhook-timestamp")
        webhook_signature = headers.get("webhook-signature")

        if not webhook_id or not webhook_timestamp or not webhook_signature:
            raise PeyWebhookVerificationError("Missing Standard Webhooks headers")

        # Verify timestamp (prevent replay attacks - max 5 min tolerance)
        try:
            timestamp = int(webhook_timestamp)
            now = int(datetime.now(timezone.utc).timestamp())
            if abs(now - timestamp) > 300:  # 5 minutes
                raise PeyWebhookVerificationError("Webhook timestamp too old or in future")
        except ValueError:
            raise PeyWebhookVerificationError("Invalid webhook timestamp format")

        # Construct signed payload: webhook_id + "." + webhook_timestamp + "." + payload
        signed_payload = f"{webhook_id}.{webhook_timestamp}.".encode() + payload

        # Verify signature (HMAC-SHA256)
        expected_signature = hmac.new(
            self.webhook_secret.encode(),
            signed_payload,
            hashlib.sha256
        ).hexdigest()

        # Standard Webhooks signature format: "v1=<signature>"
        # Extract the v1 signature
        sig_parts = webhook_signature.split(",")
        v1_signature = None
        for part in sig_parts:
            if part.startswith("v1="):
                v1_signature = part[3:]
                break

        if not v1_signature:
            raise PeyWebhookVerificationError("No v1 signature found in webhook-signature header")

        if not hmac.compare_digest(expected_signature, v1_signature):
            logger.warning("Invalid webhook signature")
            raise PeyWebhookVerificationError("Invalid webhook signature")

        logger.info(f"Webhook verified: id={webhook_id}")
        return webhook_id, timestamp

    # ---------------------------------------------------------------------
    # Response Handling
    # ---------------------------------------------------------------------

    def _handle_response(self, response: httpx.Response, model_class: type[BaseModel]) -> BaseModel:
        """Handle API response and parse into model."""
        if response.status_code == 200 or response.status_code == 201:
            return model_class(**response.json())

        error_data = {}
        try:
            error_data = response.json()
        except Exception:
            error_data = {"raw": response.text}

        error_msg = error_data.get("message") or error_data.get("error") or response.text

        if response.status_code == 400:
            raise PeyValidationError(f"Validation error: {error_msg}", status_code=400, response_data=error_data)
        elif response.status_code == 401:
            raise PeyAuthenticationError(f"Authentication failed: {error_msg}", status_code=401, response_data=error_data)
        elif response.status_code == 429:
            raise PeyRateLimitError(f"Rate limited: {error_msg}", status_code=429, response_data=error_data)
        elif response.status_code >= 500:
            raise PeyServerError(f"Server error: {error_msg}", status_code=response.status_code, response_data=error_data)
        else:
            raise PeyAPIError(f"API error ({response.status_code}): {error_msg}", status_code=response.status_code, response_data=error_data)

    def _handle_raw_response(self, response: httpx.Response) -> dict:
        """Handle API response and return raw JSON."""
        if response.status_code == 200 or response.status_code == 201:
            return response.json()

        error_data = {}
        try:
            error_data = response.json()
        except Exception:
            error_data = {"raw": response.text}

        error_msg = error_data.get("message") or error_data.get("error") or response.text

        if response.status_code == 400:
            raise PeyValidationError(f"Validation error: {error_msg}", status_code=400, response_data=error_data)
        elif response.status_code == 401:
            raise PeyAuthenticationError(f"Authentication failed: {error_msg}", status_code=401, response_data=error_data)
        elif response.status_code == 429:
            raise PeyRateLimitError(f"Rate limited: {error_msg}", status_code=429, response_data=error_data)
        elif response.status_code >= 500:
            raise PeyServerError(f"Server error: {error_msg}", status_code=response.status_code, response_data=error_data)
        else:
            raise PeyAPIError(f"API error ({response.status_code}): {error_msg}", status_code=response.status_code, response_data=error_data)


# ============================================================================
# Factory Functions
# ============================================================================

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
        import uuid
        logger.info(f"[MOCK] Creating CoDi Push for phone={request.phone_number[:3]}*** amount={request.amount}")
        return CodiPushResponse(
            transaction_id=f"mock_txn_{uuid.uuid4().hex[:12]}",
            codi_id=f"mock_codi_{uuid.uuid4().hex[:12]}",
        )

    @staticmethod
    async def create_payment_link(request: PaymentLinkRequest) -> PaymentLinkResponse:
        """Mock Payment Link creation."""
        import uuid
        logger.info(f"[MOCK] Creating Payment Link for reference={request.client_reference_id} amount={request.amount}")
        payment_link_id = f"mock_link_{uuid.uuid4().hex[:12]}"
        return PaymentLinkResponse(
            id=payment_link_id,
            url=f"https://sandbox.pey.mx/pay/{payment_link_id}",
        )

    @staticmethod
    def verify_webhook_signature(payload: bytes, headers: dict[str, str]) -> tuple[str, int]:
        """Mock webhook verification - always succeeds for development."""
        import uuid
        webhook_id = headers.get("webhook-id") or f"mock_{uuid.uuid4().hex[:12]}"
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
    return get_mock_pey_adapter()