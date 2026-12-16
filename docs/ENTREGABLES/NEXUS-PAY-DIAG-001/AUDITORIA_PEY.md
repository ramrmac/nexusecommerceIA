# AUDITORIA PEY — Integración proveedor de pagos — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Proveedor:** Pey (https://api.pey.mx)  
**Métodos objetivo:** CoDi Push, Payment Links  
**Modo:** Solo lectura — no se realizaron cobros reales  
**Clasificación de cada funcionalidad:** MOCK / IMPLEMENTADA SIN VERIFICAR / INTEGRACIÓN REAL VERIFICADA / BLOQUEADA POR CREDENCIALES / BLOQUEADA POR CONFIGURACIÓN O PROVEEDOR

---

## 1. CoDi Push

### Implementación real disponible
Archivo: `backend/app/integrations/pey_adapter.py` — clase `PeyAdapter`

Método: `create_codi_push(request: CodiPushRequest) -> CodiPushResponse`
- Endpoint Pey: `POST https://api.pey.mx/codi/pn`
- Campos: amount, phone_number (10 dígitos MX), concept, expiration (mín 360s), num_ref (máx 7 dígitos), bank_account_id, metadata
- Modelo Pydantic `CodiPushRequest` con validador de teléfono (exactamente 10 dígitos)
- Manejo de errores: TimeoutException → PeyServerError(504), RequestError → PeyServerError(503)
- Respuesta parseada en `CodiPushResponse` (transaction_id, codi_id)

### ¿Está usada por los endpoints de pagos?
**NO.** `get_pey_service()` en `payments.py` retorna `MockPeyService()`, no `PeyAdapter`.

### Clasificación: IMPLEMENTADA SIN VERIFICAR

La clase `PeyAdapter` con CoDi Push existe y está completa, pero:
1. No es invocada por ningún endpoint
2. Requiere `PEY_API_KEY` (que es `None` al arrancar desde `backend/`)
3. Nunca se ha enviado una solicitud real a Pey

---

## 2. Payment Links

### Implementación real disponible
Archivo: `backend/app/integrations/pey_adapter.py` — clase `PeyAdapter`

Método: `create_payment_link(request: PaymentLinkRequest) -> PaymentLinkResponse`
- Endpoint Pey: `POST https://api.pey.mx/payment-link/create`
- Campos: amount, success_url (HTTPS obligatorio), back_url (HTTPS obligatorio), has_tip, client_reference_id, metadata, is_multiple_payments
- Validador de URL: debe empezar con `https://`
- Respuesta parseada en `PaymentLinkResponse` (id, url)

### ¿Está usada por los endpoints de pagos?
**NO.** Misma situación que CoDi Push.

### Clasificación: IMPLEMENTADA SIN VERIFICAR

---

## 3. MockPeyService

Hay dos clases con este nombre:

### A) MockPeyService en `backend/app/api/v1/endpoints/payments.py`
Usada por `get_pey_service()` → por los endpoints reales de `/payments/cobros`.

- `create_payment(amount, currency, reference, expires_in_minutes)` → devuelve `external_id`, `qr_code_url` (sandbox.pey.mx), `qr_code_data` (codi://pay), `payment_url` (sandbox.pey.mx), `expires_at` — todo generado localmente, **sin llamar a Pey**
- `get_payment_status(external_id)` → devuelve estado **aleatorio**: `pending`, `confirmed`, `failed`, `expired`
- `verify_webhook_signature(payload, signature, secret)` → HMAC-SHA256 (mock)

### B) MockPeyService en `backend/app/integrations/pey_adapter.py`
Clase separada con `create_codi_push()` y `create_payment_link()` que devuelven IDs mock.

**Ambas son MOCK.** No llaman a la API real de Pey.

### Clasificación: MOCK

---

## 4. Webhooks (Standard Webhooks)

### Implementación real disponible
`PeyAdapter.verify_webhook_signature(payload, headers)` en `pey_adapter.py`:
- Extrae headers `webhook-id`, `webhook-timestamp`, `webhook-signature`
- Valida timestamp (tolerancia 5 min, anti-replay)
- Construye payload firmado: `webhook_id.webhook_timestamp.<body>`
- Calcula HMAC-SHA256 con `webhook_secret`
- Compara con firma `v1=` del encabezado

### ¿Está conectado a algún endpoint?
**NO.** No hay endpoint `POST /webhooks/pey` ni similar para recibir webhooks de Pey. Solo existe `GET /payments/webhooks` para listar eventos almacenados (siempre vacío).

### Clasificación: IMPLEMENTADA SIN VERIFICAR (la función de verificación existe, pero no hay endpoint receptor)

---

## 5. Configuración de credenciales

Archivo: `backend/app/core/config.py`

| Variable | Valor por defecto en código | Valor en `.env` (raíz) |
|----------|----------------------------|------------------------|
| `PEY_API_KEY` | `None` | `sk_live_oq-iYyhrHAVzwHnkEzwPX8LaU2uru6I_` |
| `PEY_API_SECRET` | `None` | (no definido) |
| `PEY_MERCHANT_ID` | `None` | (no definido) |
| `PEY_SANDBOX` | `True` | (no definido en .env) |
| `PEY_BASE_URL` | `https://api.sandbox.pey.mx` | `https://api.pey.mx` (live) |
| `PEY_WEBHOOK_SECRET` | `None` | (vacío en .env) |

### Problema crítico de configuración

Cuando el backend se ejecuta desde el directorio `backend/`, `config.py` busca `.env` en ese directorio. No existe `backend/.env`, por tanto **`PEY_API_KEY` es `None`**.

Esto se verificó ejecutando:
```python
from app.core.config import get_settings
s = get_settings()
# s.PEY_API_KEY → None
```

### Clasificación: BLOQUEADA POR CONFIGURACIÓN

El `PeyAdapter` lanza `ValueError("PEY_API_KEY is required")` si se intenta instanciar sin API key.

---

## 6. URL base del proveedor

- `PeyAdapter` usa `settings.PEY_BASE_URL` (por defecto `https://api.sandbox.pey.mx`)
- `.env` raíz define `PEY_BASE_URL=https://api.pey.mx` (entorno live/producción)
- `PEY_ENVIRONMENT=production` en `.env` raíz
- Pero `PEY_SANDBOX=True` por defecto en `config.py`

**Inconsistencia:** El `.env` apunta a producción pero el backend usa sandbox por defecto, y ni siquiera carga las credenciales.

### Clasificación: BLOQUEADA POR CONFIGURACIÓN

---

## 7. Manejo de errores HTTP y respuestas

`PeyAdapter._handle_response()` y `_handle_raw_response()`:
- 200/201 → parse respuesta
- 400 → `PeyValidationError`
- 401 → `PeyAuthenticationError`
- 429 → `PeyRateLimitError`
- ≥500 → `PeyServerError`
- Otros → `PeyAPIError`

Manejo de `httpx.TimeoutException` → `PeyServerError(504)`
Manejo de `httpx.RequestError` → `PeyServerError(503)`

### Clasificación: IMPLEMENTADA SIN VERIFICAR (código existe, nunca probado contra Pey real)

---

## 8. Tabla resumen de clasificación Pey

| Funcionalidad | Archivo | Clasificación | Evidencia |
|---------------|---------|---------------|-----------|
| CoDi Push (crear) | `pey_adapter.py:PeyAdapter.create_codi_push` | IMPLEMENTADA SIN VERIFICAR | Clase completa, no usada por endpoints |
| CoDi Push (consultar estado) | `pey_adapter.py:PeyAdapter.get_codi_push_status` | IMPLEMENTADA SIN VERIFICAR | Idem |
| Payment Links (crear) | `pey_adapter.py:PeyAdapter.create_payment_link` | IMPLEMENTADA SIN VERIFICAR | Idem |
| Payment Links (consultar) | `pey_adapter.py:PeyAdapter.get_payment_link` | IMPLEMENTADA SIN VERIFICAR | Idem |
| Webhook verification | `pey_adapter.py:PeyAdapter.verify_webhook_signature` | IMPLEMENTADA SIN VERIFICAR | Sin endpoint receptor |
| MockPeyService (endpoints) | `payments.py:MockPeyService` | MOCK | Usado por `create_cobro`, estados aleatorios |
| MockPeyService (adapter) | `pey_adapter.py:MockPeyService` | MOCK | Clase separada, no usada |
| Credenciales Pey | `config.py` + `.env` | BLOQUEADA POR CONFIGURACIÓN | `PEY_API_KEY=None` al arrancar desde backend/ |
| URL base Pey | `config.py` vs `.env` | BLOQUEADA POR CONFIGURACIÓN | Sandbox vs live inconsistente |

---

## 9. Conclusión Pey

La integración con Pey está **implementada a nivel de cliente HTTP** (`PeyAdapter` con CoDi Push y Payment Links) pero **no conectada** a los endpoints de pagos ni configurada con credenciales válidas. Los endpoints de `/payments/cobros` usan un `MockPeyService` que simula respuestas sin contactar a Pey. No se ha verificado ninguna operación real contra la API de Pey.

**No se realizaron cobros reales ni se enviaron solicitudes de pago a Pey durante esta auditoría.**
