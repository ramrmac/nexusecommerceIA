# Plan de Implementación — NEXUS-PAY-002

**Fecha:** 2026-12-15  
**Fase:** NEXUS-PAY-002 — Implementación Integración Pey/CoDi  
**Presupuesto:** 270 minutos máximos  
**Prerrequisito:** Credenciales sandbox Pey + documentación oficial (BLOQUEANTE EXTERNO)

---

## 1. Resumen del Plan

| Fase | Descripción | Tiempo | Prioridad |
|------|-------------|--------|-----------|
| 0 | Prerrequisitos externos | Bloqueante | Crítica |
| 1 | Fix bug crítico + validación entorno | 5 min | Crítica |
| 2 | Implementar PeyAdapter real | 60 min | Crítica |
| 3 | Reemplazar Mock + Tests unitarios | 35 min | Crítica |
| 4 | Test integración sandbox real | 30 min | Crítica |
| 5 | Frontend: Páginas + API Client | 75 min | Alta |
| 6 | Test E2E completo | 15 min | Alta |
| 7 | Conciliación + Extras | 50 min | Media |
| **TOTAL** | | **270 min** | |

---

## 2. Archivos a Modificar

### 2.1 Backend — Existentes

| Archivo | Cambios | Líneas Afectadas |
|---------|---------|------------------|
| `backend/app/api/v1/endpoints/payments.py` | 1. Agregar `from datetime import datetime` al inicio<br>2. Reemplazar `MockPeyService` con import de `PeyAdapter`<br>3. Actualizar `get_pey_service()` para retornar `PeyAdapter` | 1, ~120, ~200 |
| `backend/app/core/config.py` | Validar credenciales Pey en producción (ya implementado) | N/A |

### 2.2 Backend — Nuevos

| Archivo | Propósito | Estructura |
|---------|-----------|------------|
| `backend/app/integrations/__init__.py` | Exportar adapter | `from .pey_adapter import PeyAdapter` |
| `backend/app/integrations/pey_adapter.py` | **Adapter real Pey/CoDi** | Ver sección 4.1 |

### 2.3 Frontend — Existentes

| Archivo | Cambios |
|---------|---------|
| `src/services/apiClient.ts` | Agregar `payments.createCobro()`, `payments.getCobroStatus()` |
| `src/types/index.ts` | Agregar types `CreateCobroRequest`, `CreateCobroResponse` |

### 2.4 Frontend — Nuevos

| Archivo | Propósito |
|---------|-----------|
| `src/pages/Payments.tsx` | Formulario crear cobro, mostrar QR CoDi |
| `src/pages/Transactions.tsx` | Listado transacciones + polling estado |
| `src/pages/Webhooks.tsx` | Visor eventos webhook Pey |
| `src/pages/Reconciliation.tsx` | Conciliación manual |
| `src/components/ui/QRCodeDisplay.tsx` | Componente reutilizable QR |

### 2.5 Tests — Nuevos

| Archivo | Propósito |
|---------|-----------|
| `backend/tests/test_payments.py` | Tests unitarios adapter + integración HTTP |

---

## 3. Detalle de Implementación por Fase

### FASE 0: Prerrequisitos Externos (Bloqueante)
**Responsable:** Equipo proyecto  
**Tiempo:** Variable (externo)

- [ ] Obtener credenciales sandbox Pey: `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_WEBHOOK_SECRET`
- [ ] Obtener documentación oficial Pey API (endpoints, payloads, códigos error, formato QR CoDi)
- [ ] Verificar acceso a `https://api.sandbox.pey.mx`
- [ ] Confirmar si CoDi (Banxico) usa mismo endpoint o API distinta
- [ ] Configurar webhook público (ngrok/tunnel) apuntando a `/api/v1/webhooks/pey`

**Sin esto, no se puede continuar. Documentar en `BLOQUEOS_Y_DEPENDENCIAS.md`.**

---

### FASE 1: Fix Bug Crítico + Validación (5 min)
**Responsable:** Dev Backend  
**Archivo:** `backend/app/api/v1/endpoints/payments.py`

```python
# Línea 1: Agregar import
from datetime import datetime, timedelta, timezone

# Verificar que create_cobro usa datetime.fromisoformat() correctamente
# Línea ~293: transaction.expires_at = datetime.fromisoformat(pey_response["expires_at"].replace("Z", "+00:00"))
```

**Validación rápida:**
```bash
PYTHONPATH=backend python -c "
import asyncio
from httpx import ASGITransport, AsyncClient
# ... test create_cobro retorna 201 sin NameError
"
```

---

### FASE 2: Implementar PeyAdapter Real (60 min)
**Responsable:** Dev Backend  
**Archivo:** `backend/app/integrations/pey_adapter.py`

#### 4.1 Estructura PeyAdapter

```python
"""Pey/CoDi Adapter - Integración real con API Pey."""

import hmac
import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4

import httpx
from pydantic import BaseModel

from app.core.config import get_settings


class PeyConfig(BaseModel):
    api_key: str
    api_secret: str
    merchant_id: str
    webhook_secret: str
    base_url: str
    sandbox: bool


class PeyError(Exception):
    def __init__(self, message: str, status_code: int = 0, response_data: dict = None):
        self.message = message
        self.status_code = status_code
        self.response_data = response_data or {}
        super().__init__(message)


class CreatePaymentRequest(BaseModel):
    amount: float
    currency: str = "MXN"
    reference: str
    expires_in_minutes: int = 30
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_name: Optional[str] = None
    callback_url: Optional[str] = None


class CreatePaymentResponse(BaseModel):
    external_id: str
    qr_code_url: str
    qr_code_data: str  # Formato codi://
    payment_url: str
    expires_at: datetime


class PaymentStatusResponse(BaseModel):
    status: str  # pending, confirmed, failed, expired, refunded, cancelled
    confirmed_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    transaction_id: Optional[str] = None
    amount: Optional[float] = None


class PeyAdapter:
    """Cliente HTTP para API Pey/CoDi."""

    def __init__(self, config: Optional[PeyConfig] = None):
        settings = get_settings()
        self.config = config or PeyConfig(
            api_key=settings.PEY_API_KEY or "",
            api_secret=settings.PEY_API_SECRET or "",
            merchant_id=settings.PEY_MERCHANT_ID or "",
            webhook_secret=settings.PEY_WEBHOOK_SECRET or "",
            base_url=settings.PEY_BASE_URL,
            sandbox=settings.PEY_SANDBOX,
        )
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            headers = {
                "Authorization": f"Bearer {self.config.api_key}",  # CONFIRMAR con docs
                "Content-Type": "application/json",
                "X-Merchant-ID": self.config.merchant_id,
            }
            self._client = httpx.AsyncClient(
                base_url=self.config.base_url,
                headers=headers,
                timeout=30.0,
            )
        return self._client

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    # --- Operaciones Principales ---

    async def create_payment(self, request: CreatePaymentRequest) -> CreatePaymentResponse:
        """Crear cobro en Pey/CoDi."""
        client = await self._get_client()

        payload = {
            "amount": request.amount,
            "currency": request.currency,
            "reference": request.reference,
            "expires_in_minutes": request.expires_in_minutes,
        }
        if request.customer_email:
            payload["customer_email"] = request.customer_email
        if request.callback_url:
            payload["callback_url"] = request.callback_url

        try:
            response = await client.post("/cobros", json=payload)  # CONFIRMAR endpoint
            response.raise_for_status()
            data = response.json()

            return CreatePaymentResponse(
                external_id=data["external_id"],
                qr_code_url=data["qr_code_url"],
                qr_code_data=data["qr_code_data"],  # codi://pay?...
                payment_url=data["payment_url"],
                expires_at=datetime.fromisoformat(data["expires_at"].replace("Z", "+00:00")),
            )
        except httpx.HTTPStatusError as e:
            raise PeyError(
                f"Pey API error: {e.response.text}",
                status_code=e.response.status_code,
                response_data=e.response.json() if e.response.content else {},
            )

    async def get_payment_status(self, external_id: str) -> PaymentStatusResponse:
        """Consultar estado de pago."""
        client = await self._get_client()

        try:
            response = await client.get(f"/cobros/{external_id}/status")  # CONFIRMAR endpoint
            response.raise_for_status()
            data = response.json()

            return PaymentStatusResponse(
                status=data["status"],
                confirmed_at=datetime.fromisoformat(data["confirmed_at"].replace("Z", "+00:00")) if data.get("confirmed_at") else None,
                failure_reason=data.get("failure_reason"),
                transaction_id=data.get("transaction_id"),
                amount=data.get("amount"),
            )
        except httpx.HTTPStatusError as e:
            raise PeyError(
                f"Pey status error: {e.response.text}",
                status_code=e.response.status_code,
            )

    async def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Validar firma HMAC-SHA256 de webhook Pey."""
        if not self.config.webhook_secret:
            return False
        expected = hmac.new(
            self.config.webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, signature)


# Factory function para compatibilidad
async def get_pey_adapter() -> PeyAdapter:
    """Obtener instancia de PeyAdapter."""
    adapter = PeyAdapter()
    return adapter
```

#### 4.2 Actualizar `payments.py` para usar PeyAdapter

```python
# En payments.py - reemplazar MockPeyService y get_pey_service:

# Eliminar clase MockPeyService (líneas ~120-160)

# Reemplazar get_pey_service():
from app.integrations.pey_adapter import get_pey_adapter

async def get_pey_service():
    """Get Pey adapter instance."""
    return await get_pey_adapter()

# En create_cobro() y get_cobro_status():
# pey_service = await get_pey_service()  # Ya retorna PeyAdapter
# Los métodos .create_payment() y .get_payment_status() tienen misma firma
```

---

### FASE 3: Tests Unitarios Adapter (20 min) + Reemplazar Mock (15 min)
**Responsable:** Dev Backend  
**Archivo:** `backend/tests/test_payments.py`

#### 3.1 Test Unitario Adapter (Mock HTTP)

```python
"""Tests PeyAdapter (unitarios con mock HTTP)."""

import pytest
from unittest.mock import AsyncMock, patch
from app.integrations.pey_adapter import PeyAdapter, PeyConfig, PeyError, CreatePaymentRequest


@pytest.fixture
def pey_config():
    return PeyConfig(
        api_key="test_key",
        api_secret="test_secret",
        merchant_id="test_merchant",
        webhook_secret="test_webhook_secret",
        base_url="https://api.sandbox.pey.mx",
        sandbox=True,
    )


@pytest.fixture
def adapter(pey_config):
    return PeyAdapter(pey_config)


@pytest.mark.asyncio
async def test_create_payment_success(adapter):
    """Test crear pago exitoso."""
    mock_response = {
        "external_id": "pey_abc123",
        "qr_code_url": "https://api.sandbox.pey.mx/qr/REF123",
        "qr_code_data": "codi://pay?amount=100&currency=MXN&reference=REF123",
        "payment_url": "https://sandbox.pey.mx/pay/REF123",
        "expires_at": "2026-12-15T11:00:00Z",
    }

    with patch.object(adapter, "_get_client") as mock_client:
        mock_resp = AsyncMock()
        mock_resp.json.return_value = mock_response
        mock_resp.raise_for_status = lambda: None
        mock_client.return_value.post = AsyncMock(return_value=mock_resp)

        request = CreatePaymentRequest(
            amount=100.0,
            currency="MXN",
            reference="REF123",
            expires_in_minutes=30,
        )
        result = await adapter.create_payment(request)

        assert result.external_id == "pey_abc123"
        assert result.qr_code_data.startswith("codi://")
        assert result.expires_at is not None


@pytest.mark.asyncio
async def test_verify_webhook_signature(adapter):
    """Test verificación firma HMAC."""
    payload = b'{"event_id": "evt_123", "event_type": "payment.confirmed"}'
    secret = "test_webhook_secret"
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()

    assert adapter.verify_webhook_signature(payload, expected) is True
    assert adapter.verify_webhook_signature(payload, "invalid_signature") is False


@pytest.mark.asyncio
async def test_create_payment_http_error(adapter):
    """Test manejo error HTTP."""
    import httpx

    with patch.object(adapter, "_get_client") as mock_client:
        mock_resp = AsyncMock()
        mock_resp.raise_for_status.side_effect = httpx.HTTPStatusError(
            "400 Bad Request", request=AsyncMock(), response=AsyncMock(status_code=400)
        )
        mock_client.return_value.post = AsyncMock(return_value=mock_resp)

        request = CreatePaymentRequest(amount=100, currency="MXN", reference="REF123")

        with pytest.raises(PeyError) as exc_info:
            await adapter.create_payment(request)

        assert exc_info.value.status_code == 400
```

#### 3.2 Test Integración HTTP (End-to-End con Mock)

```python
"""Tests HTTP integración payments endpoints."""

import pytest
from app.models.user import User, UserStatus, Workspace


async def _ensure_workspace(db_session):
    u = User(email="pay@test.com", hashed_password="x", full_name="Pay", status=UserStatus.ACTIVE)
    db_session.add(u)
    await db_session.flush()
    ws = Workspace(name="WS Pay", slug=f"ws-pay-{u.id}", owner_id=u.id, is_active=True)
    db_session.add(ws)
    await db_session.flush()
    from sqlalchemy import insert
    from app.models.user import user_workspace
    await db_session.execute(insert(user_workspace).values(user_id=u.id, workspace_id=ws.id))
    await db_session.flush()
    return u


@pytest.mark.asyncio
async def test_create_cobro_mock(client, db_session):
    """Test crear cobro usando MockPeyService (antes de adapter real)."""
    user = await _ensure_workspace(db_session)
    # Login
    r = await client.post("/api/v1/auth/login", data={"username": "pay@test.com", "password": "x"})
    token = r.json()["access_token"]

    r = await client.post("/api/v1/payments/cobros", json={
        "amount": 100.0,
        "currency": "MXN",
        "origin": "direct_sale",
        "provider": "pey",
        "payment_method": "codi_qr",
    }, headers={"Authorization": f"Bearer {token}"})

    assert r.status_code == 201, r.text
    data = r.json()
    assert data["reference"].startswith("NEX-")
    assert data["qr_code_data"].startswith("codi://")
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_get_cobro_status(client, db_session):
    """Test consultar estado cobro."""
    user = await _ensure_workspace(db_session)
    r = await client.post("/api/v1/auth/login", data={"username": "pay@test.com", "password": "x"})
    token = r.json()["access_token"]

    # Crear
    r = await client.post("/api/v1/payments/cobros", json={
        "amount": 100.0, "currency": "MXN", "provider": "pey"
    }, headers={"Authorization": f"Bearer {token}"})
    ref = r.json()["reference"]

    # Consultar
    r = await client.get(f"/api/v1/payments/cobros/{ref}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["reference"] == ref


@pytest.mark.asyncio
async def test_list_transactions(client, db_session):
    """Test listar transacciones."""
    user = await _ensure_workspace(db_session)
    r = await client.post("/api/v1/auth/login", data={"username": "pay@test.com", "password": "x"})
    token = r.json()["access_token"]

    r = await client.get("/api/v1/payments", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "items" in r.json()


@pytest.mark.asyncio
async def test_webhook_pey_idempotencia(client, db_session):
    """Test webhook Pey idempotencia (ya existe en test_webhooks.py)."""
    pass  # Cubierto por test_webhooks.py
```

---

### FASE 4: Test Integración Sandbox Real (30 min)
**Responsable:** Dev Backend + QA  
**Prerrequisito:** Credenciales sandbox configuradas en `.env`

#### Checklist Test Sandbox

```bash
# 1. Configurar .env con credenciales reales
PEY_API_KEY=sk_test_...
PEY_API_SECRET=...
PEY_MERCHANT_ID=...
PEY_WEBHOOK_SECRET=whsec_...
PEY_SANDBOX=true
PEY_BASE_URL=https://api.sandbox.pey.mx

# 2. Ejecutar backend
cd backend && python -m uvicorn app.main:app --reload

# 3. Test manual crear cobro (curl o Postman)
curl -X POST http://localhost:8000/api/v1/payments/cobros \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 10.0, "currency": "MXN", "provider": "pey", "payment_method": "codi_qr"}'

# Verificar respuesta:
# - external_id real de Pey
# - qr_code_data con formato codi://pay?amount=10&currency=MXN&reference=...
# - qr_code_url accesible
# - payment_url accesible

# 4. Test webhook real (usar ngrok)
# ngrok http 8000
# Configurar webhook en dashboard Pey → https://xxxx.ngrok-free.app/api/v1/webhooks/pey

# 5. Simular pago en sandbox Pey
# - Escanear QR o usar payment_url
# - Completar pago prueba
# - Verificar webhook recibido en logs
# - Verificar Transaction.status = CONFIRMED en BD

# 6. Test polling estado
curl http://localhost:8000/api/v1/payments/cobros/<reference> \
  -H "Authorization: Bearer <token>"
# Verificar status = confirmed
```

**Criterios de Éxito Sandbox:**
- [ ] Crear cobro retorna `external_id` real de Pey
- [ ] QR CoDi escaneable y abre app bancaria
- [ ] Webhook firma HMAC válida
- [ ] Webhook actualiza Transaction a CONFIRMED
- [ ] Polling `/cobros/{ref}` retorna status confirmed
- [ ] No errores 500 en logs

---

### FASE 5: Frontend - Páginas + API Client (75 min)
**Responsable:** Dev Frontend

#### 5.1 Types (`src/types/index.ts`)

```typescript
// Agregar al final de Payments Types
export interface CreateCobroRequest {
  amount: number;
  currency?: string;
  origin?: TransactionOrigin;
  provider?: PaymentProvider;
  payment_method?: string;
  customer_email?: string;
  customer_phone?: string;
  customer_name?: string;
  merchant_account?: string;
  merchant_name?: string;
  affiliate_network?: string;
  affiliate_product_id?: string;
  tracking_id?: string;
  subid?: string;
  expires_in_minutes?: number;
  idempotency_key?: string;
}

export interface CreateCobroResponse {
  id: string;
  reference: string;
  external_id: string | null;
  amount: number;
  currency: string;
  status: string;
  payment_method: string | null;
  qr_code_url: string | null;
  qr_code_data: string | null;
  payment_url: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
}
```

#### 5.2 API Client (`src/services/apiClient.ts`)

```typescript
// En objeto payments:
createCobro: (data: CreateCobroRequest) =>
  apiClient.post<CreateCobroResponse>('/payments/cobros', data),

getCobroStatus: (reference: string) =>
  apiClient.get<Transaction>(`/payments/cobros/${reference}`),
```

#### 5.3 Componente QR (`src/components/ui/QRCodeDisplay.tsx`)

```tsx
import React from 'react';
import { clsx } from 'clsx';
import QRCode from 'qrcode.react'; // Nueva dependencia: npm i qrcode.react @types/qrcode.react

interface QRCodeDisplayProps {
  qrData: string;           // codi://pay?amount=...
  qrUrl?: string;           // https://api.sandbox.pey.mx/qr/...
  paymentUrl?: string;      // https://sandbox.pey.mx/pay/...
  amount: number;
  currency: string;
  reference: string;
  expiresAt?: string;
  onCopy?: () => void;
}

export function QRCodeDisplay({
  qrData,
  qrUrl,
  paymentUrl,
  amount,
  currency,
  reference,
  expiresAt,
  onCopy,
}: QRCodeDisplayProps) {
  const [copied, setCopied] = React.useState(false);

  return (
    <div className="space-y-gutter-md">
      <div className="flex items-center justify-center">
        {qrUrl ? (
          <img src={qrUrl} alt={`QR CoDi ${reference}`} className="w-48 h-48" />
        ) : (
          <QRCode
            value={qrData}
            size={192}
            level="M"
            includeMargin={true}
            bgColor="#ffffff"
            fgColor="#000000"
          />
        )}
      </div>

      <div className="text-center space-y-gutter-xs">
        <p className="font-headline text-headline-sm text-on-surface">
          Pagar {amount.toLocaleString('es-MX')} {currency}
        </p>
        <p className="font-body text-body-sm text-on-surface-variant">
          Ref: {reference}
        </p>
        {expiresAt && (
          <p className="font-body text-body-sm text-warning">
            Expira: {new Date(expiresAt).toLocaleString('es-MX')}
          </p>
        )}
      </div>

      <div className="flex flex-col sm:flex-row gap-gutter-sm">
        {paymentUrl && (
          <a
            href={paymentUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="btn-primary w-full sm:w-auto"
          >
            Abrir en navegador
          </a>
        )}
        <button
          onClick={() => {
            navigator.clipboard.writeText(qrData);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
            onCopy?.();
          }}
          className="btn-secondary w-full sm:w-auto"
        >
          {copied ? '¡Copiado!' : 'Copiar enlace CoDi'}
        </button>
      </div>
    </div>
  );
}
```

#### 5.4 Página Payments (`src/pages/Payments.tsx`)

```tsx
import React, { useState } from 'react';
import { clsx } from 'clsx';
import { Button, Input, Select, Textarea } from '../components/ui/FormComponents'; // Asumir componentes base
import { QRCodeDisplay } from '../components/ui/QRCodeDisplay';
import { apiClient } from '../services/apiClient';
import { CreateCobroRequest, CreateCobroResponse, PaymentProvider, TransactionOrigin } from '../types';
import { formatMoney } from '../utils/formatters';

export function Payments() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CreateCobroResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [formData, setFormData] = useState<CreateCobroRequest>({
    amount: 100,
    currency: 'MXN',
    origin: 'direct_sale',
    provider: 'pey',
    payment_method: 'codi_qr',
    customer_email: '',
    expires_in_minutes: 30,
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiClient.payments.createCobro(formData);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error al crear cobro');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'number' ? parseFloat(value) : value,
    }));
  };

  return (
    <div className="space-y-gutter-lg max-w-2xl">
      <div>
        <h1 className="font-headline text-display-lg text-on-surface">Crear Cobro Pey/CoDi</h1>
        <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">
          Genera un código QR CoDi para recibir pagos directos
        </p>
      </div>

      {error && (
        <div className="p-gutter-md bg-error-container/10 border border-error rounded-md text-error">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-gutter-md">
        <div className="grid gap-gutter-md sm:grid-cols-2">
          <div>
            <label className="font-label text-label-md text-on-surface">Monto (MXN)</label>
            <Input
              type="number"
              name="amount"
              value={formData.amount}
              onChange={handleChange}
              min="1"
              step="0.01"
              required
              className="mt-gutter-xs"
            />
          </div>
          <div>
            <label className="font-label text-label-md text-on-surface">Método de Pago</label>
            <Select
              name="payment_method"
              value={formData.payment_method}
              onChange={handleChange}
              className="mt-gutter-xs"
            >
              <option value="codi_qr">CoDi QR</option>
              <option value="codi_link">CoDi Link</option>
            </Select>
          </div>
        </div>

        <div>
          <label className="font-label text-label-md text-on-surface">Email Cliente (opcional)</label>
          <Input
            type="email"
            name="customer_email"
            value={formData.customer_email}
            onChange={handleChange}
            placeholder="cliente@ejemplo.com"
            className="mt-gutter-xs"
          />
        </div>

        <div>
          <label className="font-label text-label-md text-on-surface">Minutos de Expiración</label>
          <Input
            type="number"
            name="expires_in_minutes"
            value={formData.expires_in_minutes}
            onChange={handleChange}
            min="5"
            max="1440"
            className="mt-gutter-xs"
          />
        </div>

        <Button type="submit" disabled={loading} className="w-full sm:w-auto" leftIcon={<span className="material-symbols-outlined">qr_code</span>}>
          {loading ? 'Generando...' : 'Generar QR CoDi'}
        </Button>
      </form>

      {result && (
        <div className="card-elevated p-gutter-lg space-y-gutter-md animate-fade-in">
          <h2 className="font-headline text-headline-md text-on-surface">¡Cobro Creado!</h2>
          <QRCodeDisplay
            qrData={result.qr_code_data}
            qrUrl={result.qr_code_url}
            paymentUrl={result.payment_url}
            amount={result.amount}
            currency={result.currency}
            reference={result.reference}
            expiresAt={result.expires_at}
          />
          <div className="pt-gutter-md border-t border-outline-variant">
            <p className="font-body text-body-sm text-on-surface-variant">
              Comparte el código QR o el enlace de pago con tu cliente.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
```

#### 5.5 Página Transactions (`src/pages/Transactions.tsx`)

```tsx
import React, { useState, useEffect } from 'react';
import { clsx } from 'clsx';
import { DataTable } from '../components/ui/DataTable';
import { StatusBadge } from '../components/ui/StatusBadge';
import { apiClient } from '../services/apiClient';
import { Transaction, TransactionStatus, PaymentProvider, TransactionOrigin } from '../types';
import { formatMoney } from '../utils/formatters';
import { PaginationParams } from '../services/apiClient';

const STATUS_COLORS: Record<string, 'success' | 'warning' | 'error' | 'status'> = {
  confirmed: 'success',
  pending: 'warning',
  processing: 'status',
  failed: 'error',
  expired: 'error',
  refunded: 'status',
  cancelled: 'status',
  disputed: 'error',
};

const ORIGIN_LABELS: Record<string, string> = {
  direct_sale: 'Venta Directa',
  affiliate_commission: 'Comisión Afiliado',
  manual: 'Manual',
};

export function Transactions() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({ page: 1, page_size: 20, total: 0 });
  const [filters, setFilters] = useState<Partial<PaginationParams>>({});
  const [pollingRef, setPollingRef] = useState<Record<string, NodeJS.Timeout>>({});

  const fetchTransactions = async () => {
    setLoading(true);
    try {
      const response = await apiClient.payments.getTransactions({
        page: pagination.page,
        page_size: pagination.page_size,
        ...filters,
      });
      setTransactions(response.items);
      pagination.total = response.total;
    } catch (err) {
      console.error('Error fetching transactions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTransactions();
  }, [pagination.page, filters]);

  // Polling para transacciones pendientes
  useEffect(() => {
    const pendingRefs = transactions
      .filter(t => ['pending', 'processing'].includes(t.status))
      .map(t => t.reference);

    // Limpiar polling antiguos
    Object.keys(pollingRef).forEach(ref => {
      if (!pendingRefs.includes(ref)) {
        clearInterval(pollingRef[ref]);
        delete pollingRef[ref];
      }
    });

    // Iniciar polling nuevos
    pendingRefs.forEach(ref => {
      if (!pollingRef[ref]) {
        const interval = setInterval(async () => {
          try {
            const updated = await apiClient.payments.getCobroStatus(ref);
            setTransactions(prev => prev.map(t =>
              t.reference === ref ? updated : t
            ));
            if (['confirmed', 'failed', 'expired', 'cancelled'].includes(updated.status)) {
              clearInterval(pollingRef[ref]);
              delete pollingRef[ref];
            }
          } catch (err) {
            console.error(`Polling error for ${ref}:`, err);
          }
        }, 10000); // Cada 10 segundos
        pollingRef[ref] = interval;
      });
    }, [transactions]);

  useEffect(() => () => {
    Object.values(pollingRef).forEach(clearInterval);
  }, []);

  const columns = [
    { key: 'reference', header: 'Referencia', render: (v: string) => <code className="font-mono text-mono-sm">{v}</code> },
    { key: 'amount', header: 'Monto', render: (v: number) => formatMoney({ amount: v, currency: 'MXN' }), align: 'right' },
    { key: 'currency', header: 'Moneda' },
    { key: 'status', header: 'Estado', render: (v: string) => (
      <StatusBadge variant="dot" dotColor={STATUS_COLORS[v] || 'status'}>
        {v.charAt(0).toUpperCase() + v.slice(1)}
      </StatusBadge>
    ), align: 'center' },
    { key: 'origin', header: 'Origen', render: (v: string) => ORIGIN_LABELS[v] || v },
    { key: 'provider', header: 'Proveedor', render: (v: string) => v.toUpperCase() },
    { key: 'created_at', header: 'Creado', render: (v: string) => new Date(v).toLocaleString('es-MX') },
    {
      key: 'actions',
      header: 'Acciones',
      render: (_: unknown, row: Transaction) => (
        <Button
          size="sm"
          variant="secondary"
          onClick={() => fetchTransactions()} // Refrescar
          disabled={!['pending', 'processing'].includes(row.status)}
        >
          Actualizar
        </Button>
      ),
      align: 'center',
      width: '100px',
    },
  ];

  return (
    <div className="space-y-gutter-lg">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Transacciones</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">
            Pagos Pey/CoDi y comisiones afiliados
          </p>
        </div>
        <Button variant="primary" leftIcon={<span className="material-symbols-outlined">qr_code</span>}>
          Nuevo Cobro
        </Button>
      </div>

      <DataTable
        data={transactions}
        columns={columns}
        loading={loading}
        pagination={{
          page: pagination.page,
          pageSize: pagination.page_size,
          total: pagination.total,
          onPageChange: (page) => setPagination(p => ({ ...p, page })),
          onPageSizeChange: (page_size) => setPagination(p => ({ ...p, page_size, page: 1 })),
        }}
        emptyMessage="No hay transacciones"
      />
    </div>
  );
}
```

#### 5.6 Páginas Webhooks y Reconciliation (Esqueleto)

```tsx
// src/pages/Webhooks.tsx - Lista eventos webhook con filtro por provider/status
// src/pages/Reconciliation.tsx - Tabla reconciliations con acciones match/manual
```

---

### FASE 6: Test E2E Completo (15 min)
**Responsable:** Dev Full Stack

```bash
# 1. Iniciar backend
cd backend && python -m uvicorn app.main:app --reload

# 2. Iniciar frontend
npm run dev

# 3. Flujo manual en navegador:
# - Login → /payments
# - Crear cobro $50 MXN
# - Ver QR CoDi generado
# - Copiar enlace / escanear QR
# - (En sandbox real) Completar pago
# - Ver polling actualiza estado a CONFIRMED
# - Ir a /payments/transactions → ver transacción confirmada

# 4. Test automatizado (si hay test_e2e.py):
# PYTHONPATH=backend python -m pytest backend/tests/test_payments.py::test_e2e_cobro_flow -v
```

---

### FASE 7: Conciliación + Extras (50 min) - Opcional
**Responsable:** Dev Backend

| Tarea | Tiempo | Descripción |
|-------|--------|-------------|
| Job conciliación periódica | 30 min | Comparar transactions CONFIRMED vs reporte Pey diario |
| Webhook retry logic | 10 min | Reintentar webhooks FAILED con backoff exponencial |
| Limpieza PENDING expirados | 10 min | Job cron: PENDING + expires_at < now → EXPIRED |

---

## 4. Criterios de Aceptación NEXUS-PAY-002

| Criterio | Verificación |
|----------|--------------|
| **Bug fix** | `create_cobro` retorna 201 sin `NameError: datetime` |
| **Adapter real** | `PeyAdapter.create_payment()` llama API real, retorna `external_id`, `qr_code_data` válido |
| **Webhook real** | HMAC válido, timestamp válido, actualiza Transaction a CONFIRMED |
| **Polling** | `GET /cobros/{ref}` retorna status sincronizado con Pey |
| **Frontend QR** | Página `/payments` muestra QR CoDi escaneable, botón copiar enlace |
| **Frontend List** | `/payments/transactions` lista transacciones, polling actualiza estado |
| **Tests** | `test_payments.py` pasa (unit + HTTP mock + sandbox real opcional) |
| **Separación circuitos** | `Transaction.origin=DIRECT_SALE` para pagos Pey, `AFFILIATE` para comisiones |
| **No mezclado** | Reportes distinguen `commissions_verified` (afiliados) vs `transactions.confirmed_at` (directo) |

---

## 5. Riesgos y Mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Credenciales Pey no llegan | Alta | Bloquea todo | Iniciar gestión YA; preparar mock completo |
| Docs Pey incompletas | Media | Retraso adapter | Preparar adapter flexible; logging exhaustivo |
| Formato QR CoDi distinto | Baja | QR no escaneable | Verificar con docs; probar escaneo app bancaria |
| Webhook no llega (ngrok) | Media | No actualiza estado | Verificar ngrok HTTPS; logs Pey; fallback polling |
| Rate limit Pey | Baja | Errores 429 | Retry con backoff en adapter |
| CoDi API distinta | Media | Doble trabajo | Verificar YA con Pey; si distinta, adapter separado |

---

## 6. Entregables NEXUS-PAY-002

| Archivo | Tipo |
|---------|------|
| `backend/app/integrations/pey_adapter.py` | Nuevo |
| `backend/app/integrations/__init__.py` | Nuevo |
| `backend/tests/test_payments.py` | Nuevo |
| `src/pages/Payments.tsx` | Nuevo |
| `src/pages/Transactions.tsx` | Nuevo |
| `src/pages/Webhooks.tsx` | Nuevo |
| `src/pages/Reconciliation.tsx` | Nuevo |
| `src/components/ui/QRCodeDisplay.tsx` | Nuevo |
| `src/types/index.ts` | Modificado |
| `src/services/apiClient.ts` | Modificado |
| `backend/app/api/v1/endpoints/payments.py` | Modificado (fix + adapter) |
| `backend/app/integrations/__init__.py` | Nuevo |

---

**Plan listo para ejecutar tras resolver prerrequisitos externos.**