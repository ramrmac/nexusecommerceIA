# AUDITORIA BACKEND — Pagos — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Área:** Backend (FastAPI + Python 3.11 + SQLAlchemy async + SQLite)  
**Puerto:** 8000  
**Modo:** Solo lectura  

---

## 1. Routers de pagos registrados en FastAPI

Archivo: `backend/app/api/v1/router.py`

El router de pagos está registrado con prefijo `/payments`:

```python
api_router.include_router(payments.router, prefix="/payments", tags=["Payments"])
```

Todos los endpoints quedan bajo `/api/v1/payments/*`.

---

## 2. Endpoints reales disponibles (verificados en código)

Archivo: `backend/app/api/v1/endpoints/payments.py`

| Método | Endpoint | Función | Estado |
|--------|----------|---------|--------|
| POST | `/payments/cobros` | `create_cobro()` | ✅ Existe |
| GET | `/payments/cobros/{reference}` | `get_cobro_status()` | ✅ Existe |
| GET | `/payments/transactions` | `list_transactions()` | ✅ Existe |
| GET | `/payments/webhooks` | `list_webhook_events()` | ✅ Existe |
| GET | `/payments/reconciliations` | `list_reconciliations()` | ✅ Existe |

### Endpoints que el frontend llama PERO el backend NO expone

| Método | Endpoint (llamado por frontend) | Backend lo expone? |
|--------|--------------------------------|-------------------|
| POST | `/payments/reconcile` | ❌ No |
| GET | `/payments/connections` | ❌ No |
| POST | `/payments/connections/{id}/test` | ❌ No |

---

## 3. Esquemas Pydantic y modelos

### Schemas en `payments.py`

- `PaymentRequestCreate` — campos: amount, currency, origin, provider, payment_method, customer_email, customer_phone, customer_name, merchant_account, merchant_name, affiliate_network, affiliate_product_id, tracking_id, subid, expires_in_minutes, idempotency_key
- `PaymentRequestResponse` — respuesta de creación de cobro
- `TransactionResponse` — respuesta de consulta de transacción
- `PaginatedTransactions` — listado paginado
- `WebhookEventResponse`, `ReconciliationResponse`

### Modelos SQLAlchemy en `backend/app/models/payment.py`

| Modelo | Tabla | Campos clave |
|--------|-------|--------------|
| `Transaction` | `transactions` | reference, external_id, amount, currency, net_amount, fee_amount, fee_percentage, origin, provider, status, payment_method, qr_code_url, qr_code_data, payment_url, expires_at, customer_email, customer_phone, customer_name, workspace_id, idempotency_key, reconciliation_status, provider_response, provider_metadata, provider_transaction_id, provider_payment_link_id, provider_codi_id, client_reference_id, is_simulated, created_at, updated_at |
| `WebhookEvent` | `webhook_events` | payload, headers, signature, signature_valid, timestamp_valid, status, error_message, retry_count, max_retries, transaction_id, workspace_id, received_at, processed_at |
| `Reconciliation` | `reconciliaciones` | internal_transaction_id, external_transaction_id, internal_amount, external_amount, difference, status, match_type, confidence, resolved_at, resolved_by, resolution_notes, provider, provider_batch_id, provider_settlement_date, workspace_id |

### Enums

- `TransactionOrigin`: AFFILIATE, DIRECT_SALE, MANUAL
- `TransactionStatus`: PENDING, PROCESSING, CONFIRMED, FAILED, EXPIRED, REFUNDED, DISPUTED, CANCELLED
- `PaymentProvider`: PEY, CODI, STRIPE, MERCADO_PAGO, PAYPAL, MANUAL
- `PaymentMethod`: CODI_PUSH, PAYMENT_LINK, CODI_QR, CARD, OTHER

---

## 4. Autenticación y permisos

Todos los endpoints de pagos dependen de `get_current_user` (importado de `app.api.v1.endpoints.auth`), que valida el JWT Bearer token.

En `create_cobro()`:
- Valida que el usuario pertenezca a un workspace (`workspace_id`)
- Si no hay workspace, retorna `400 Bad Request`
- Usa `workspace_id` para filtrar transacciones por usuario

---

## 5. Persistencia en SQLite

Base de datos: `nexus.db` (SQLite, SQLAlchemy async)

Tablas verificadas existentes:
- `transactions` — 1 registro
- `webhook_events` — 0 registros
- `reconciliaciones` — 0 registros

Registro de muestra en `transactions`:
- reference: `NEX-29999A1DCB9B`
- amount: 1250.0 MXN
- provider: PEY
- status: PENDING
- payment_method: codi_push
- qr_code_url: `https://api.sandbox.pey.mx/qr/NEX-29999A1DCB9B`
- payment_url: `https://sandbox.pey.mx/pay/NEX-29999A1DCB9B`
- is_simulated: 0 (falso — creado por MockPeyService)
- workspace_id: presente

---

## 6. Estados de pago permitidos

`TransactionStatus`: PENDING, PROCESSING, CONFIRMED, FAILED, EXPIRED, REFUNDED, DISPUTED, CANCELLED

En `get_cobro_status()`: si la transacción está PENDING o PROCESSING y tiene `external_id`, se consulta `MockPeyService.get_payment_status()` que devuelve un estado aleatorio (`pending`, `confirmed`, `failed`, `expired`).

---

## 7. Servicio Pey usado por los endpoints

### `get_pey_service()` (línea ~130 de payments.py)

```python
async def get_pey_service():
    """Get Pey service instance."""
    # TODO: Replace with real Pey client when credentials available
    return MockPeyService()
```

Siempre retorna `MockPeyService()` (clase simple definida en el mismo archivo), NO la clase `PeyAdapter` de `pey_adapter.py`.

### `MockPeyService` (en payments.py)

- `create_payment()` → devuelve `external_id`, `qr_code_url`, `qr_code_data`, `payment_url`, `expires_at` generados localmente (sin llamar a Pey)
- `get_payment_status()` → devuelve estado aleatorio: `pending`, `confirmed`, `failed`, `expired`
- `verify_webhook_signature()` → verificación HMAC-SHA256 (mock)

### `PeyAdapter` (en `backend/app/integrations/pey_adapter.py`)

Clase completa con implementación real de:
- `create_codi_push(request)` → POST `/codi/pn` en Pey API
- `create_payment_link(request)` → POST `/payment-link/create` en Pey API
- `get_codi_push_status(transaction_id)` → GET `/codi/pn/{id}`
- `get_payment_link(payment_link_id)` → GET `/payment-link/{id}`
- `verify_webhook_signature(payload, headers)` → verificación Standard Webhooks (HMAC-SHA256 con tolerancia de 5 min)

**Pero `PeyAdapter` no es usada por ningún endpoint de pagos.** Solo se puede instanciar vía `get_pey_adapter()` o `get_mock_pey_adapter()` (funciones factory al final del archivo).

---

## 8. Errores y excepciones

- `PeyAPIError` (base), `PeyAuthenticationError` (401), `PeyRateLimitError` (429), `PeyServerError` (500/503), `PeyValidationError` (400), `PeyWebhookVerificationError`
- FastAPI `HTTPException` para 400 (sin workspace), 404 (pago no encontrado)
- Manejo de `httpx.TimeoutException` y `httpx.RequestError` en `PeyAdapter`

---

## 9. Respuestas HTTP y excepciones de `create_cobro`

- 201 Created: `PaymentRequestResponse` con datos del cobro
- 400 Bad Request: "User must belong to a workspace"
- 401: si el JWT es inválido (manejado por `get_current_user`)

---

## 10. Archivos backend relevantes

| Archivo | Relevancia |
|---------|------------|
| `backend/app/api/v1/endpoints/payments.py` | Endpoints de cobro, transacciones, webhooks, reconciliaciones; MockPeyService |
| `backend/app/integrations/pey_adapter.py` | PeyAdapter real (CoDi Push, Payment Links, webhooks) — NO USADO |
| `backend/app/models/payment.py` | Modelos Transaction, WebhookEvent, Reconciliation |
| `backend/app/core/config.py` | Configuración; PEY_API_KEY leído como None desde backend/ |
| `backend/app/api/v1/router.py` | Registro del router /payments |
| `backend/app/main.py` | App FastAPI, CORS, lifespan, health checks |

---

## Resumen de problemas backend

1. `POST /payments/reconcile`, `GET /payments/connections`, `POST /payments/connections/{id}/test` no existen (frontend los llama).
2. `get_pey_service()` usa `MockPeyService`, no `PeyAdapter` — no hay integración real con Pey.
3. `PEY_API_KEY` es `None` al cargar config desde directorio `backend/` (falta `backend/.env`).
4. El endpoint de cobro usa path `/payments/cobros` pero el frontend consulta transacciones por `/payments/transactions/{id}` (ruta inconsistente).
5. No hay endpoint POST para recibir webhooks de Pey (solo GET para listarlos).
