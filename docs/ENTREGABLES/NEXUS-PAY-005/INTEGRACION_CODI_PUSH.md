# INTEGRACIÓN CODI PUSH — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  
**Estado:** Implementación simulada (mock) — integración real pendiente de credenciales  

---

## 1. Referencia oficial

- **Documentación:** https://docs.pey.mx/docs/api/create-push-notification/
- **Endpoint:** `POST https://api.pey.mx/codi/pn`
- **Método:** `POST`
- **Autenticación:** `Bearer <PEY_API_KEY>`

---

## 2. Contrato de CoDi Push

### 2.1 Solicitud (CodiPushRequest)

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `amount` | `float` | **Sí** | Importe en MXN. debe ser > 0 y ≤ 1,000,000 |
| `phoneNumber` | `string` | **Sí** | Teléfono del pagador. Debe ser exactamente 10 dígitos |
| `concept` | `string` | **Sí** | Concepto del cobro. mín. 1, máx. 100 caracteres |
| `expiration` | `int` | No (default: 360) | Segundos hasta expiración. Mín. 360 |
| `numRef` | `string` | No | Referencia numérica. Patrón: `^\d{1,7}$` (máx. 7 dígitos) |
| `bankAccountId` | `string` | No | Cuenta bancaria CoDi habilitada |
| `metadata` | `dict[str, str]` | No | Pares clave/valor escalares |

**Validaciones:**
- `phoneNumber`: el script extrae solo dígitos y debe tener longitud exacta de 10.
- `amount`: debe ser `float` positivo y ≤ 1,000,000.
- `expiration`: si no se provee, usa el default de 360 segundos (6 minutos).

### 2.2 Respuesta (CodiPushResponse)

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `transaction_id` | `string` | Identificador interno de la transacción |
| `codi_id` | `string` | Identificador CoDi dentro del sistema de Pey |

### 2.3 Flujo esperado

```
1. Frontend recolecta datos del usuario:
   - Importe (amount)
   - Teléfono (phoneNumber, 10 dígitos MX)
   - Concepto (concept)
   - Expiración (expiration, opcional)

2. Frontend llama a api.payments.createCobro({
       amount,
       currency: "MXN",
       payment_method: "codi_push",
       customer_phone: phoneNumber,
       customer_name: name,
       expires_in_minutes: expiration_minutes
   })

3. Backend valida permisos y datos

4. Backend crea Transaction con is_simulated=True

5. Backend llama MockPeyService.create_payment() o PeyAdapter.create_codi_push()
   - Este último envaría POST /codi/pn con el payload oficial

6. Backend registra external_id, qr_code_url, payment_url

7. Frontend muestra confirmación:
   - Referencia
   - Importe
   - "[Simulado]" badge (si modo mock)
   - QR code URL
   - Payment URL
```

---

## 3. Modelo Pydantic en backend (CodiPushRequest)

```python
class CodiPushRequest(BaseModel):
    amount: float = Field(..., gt=0, le=1_000_000, description="Importe MXN")
    phone_number: str = Field(..., description="Teléfono del pagador (10 dígitos)")
    concept: str = Field(..., min_length=1, max_length=100, description="Concepto del cobro")
    expiration: int = Field(default=360, ge=360, description="Segundos hasta expiración")
    num_ref: Optional[str] = Field(default=None, pattern=r"^\d{1,7}$", description="Referencia numérica")
    bank_account_id: Optional[str] = Field(default=None, description="Cuenta bancaria CoDi habilitada")
    metadata: Optional[dict[str, str]] = Field(default=None, description="Pares clave/valor escalares")

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        digits = "".join(filter(str.isdigit, v))
        if len(digits) != 10:
            raise ValueError("phone_number must be exactly 10 digits")
        return digits
```

---

## 4. Respuesta esperada del backend (PaymentRequestResponse)

```python
class PaymentRequestResponse(BaseModel):
    id: str
    reference: str
    external_id: str | None  ← "pey_XXXXXXXX" (assignado por MockPeyService/PeyAdapter)
    amount: float
    currency: str  "MXN"
    status: str  "pending" (estable, no aleatorio)
    payment_method: str | None  "codi_push"
    qr_code_url: str | None  "https://api.sandbox.pey.mx/qr/XXXXXXXX"
    qr_code_data: str | None  "codi://pay?amount=XXX&currency=MXN&reference=XXXXXXX"
    payment_url: str | None  "https://sandbox.pey.mx/pay/XXXXXXXX"
    expires_at: str | None
    created_at: str
    updated_at: str
    is_simulated: bool = False
```

---

## 5. Integración actual (Mock - NEXUS-PAY-005)

### 4.1 MockPeyService.create_payment() (backend/app/api/v1/endpoints/payments.py)

```python
@staticmethod
async def create_payment(
    amount: float,
    currency: str,
    reference: str,
    expires_in_minutes: int = 30,
) -> dict:
    import uuid
    from datetime import datetime, timedelta, timezone

    # En implementación real, llamar a Pey API
    return {
        "external_id": f"pey_{uuid.uuid4().hex[:12]}",
        "qr_code_url": f"https://api.sandbox.pey.mx/qr/{reference}",
        "qr_code_data": f"codi://pay?amount={amount}&currency={currency}&reference={reference}",
        "payment_url": f"https://sandbox.pey.mx/pay/{reference}",
        "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)).isoformat(),
    }
```

**NOTA:** Esta función devuelve datos simulados sin llamar a la API real de Pey. `is_simulated=True` se persiste en la transacción.

### 4.2 get_payment_status (backend/app/api/v1/endpoints/payments.py)

```python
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
```

**NOTA:** Devuelve `"pending"` fijo. No usa `random.choice()` como antes.

---

## 5. Flujo completado en pruebas E2E

```
1. Usuario llena formulario en /payments:
   - amount: 500
   - currency: MXN
   - payment_method: codi_push
   - customer_name: "Test User"
   - customer_email: "test@test.com"
   - customer_phone: "5512345678" (10 dígitos)
   - expires_in_minutes: 30

2. Frontend: api.payments.createCobro({
       amount: 500,
       currency: "MXN",
       payment_method: "codi_push",
       customer_phone: "5512345678",
       customer_name: "Test User",
       expires_in_minutes: 30
   })

3. Backend create_cobro():
   - Valida JWT + workspace_id
   - Crea Transaction(is_simulated=True)
   - MockPeyService.create_payment(500, "MXN", "NEX-XXXXXXX", 30)
   - Retorna PaymentRequestResponse con is_simulated=True

4. Frontend muestra confirmación:
   - Referencia: NEX-XXXXXXX
   - Importe: $500 MXN
   - Método: CoDi Push
   - Estado: Pendiente
   - "[Simulado]" badge
   - QR code URL: https://api.sandbox.pey.mx/qr/NEX-XXXXXXX
   - Payment URL: https://sandbox.pey.mx/pay/NEX-XXXXXXX

5. Frontend: api.payments.getCobro("NEX-XXXXXXX")
   → Retorna TransactionResponse con status="pending", is_simulated=True
   → El status no cambia en consultas sucesivas (estable)
```

---

## 6. Integración real (pendiente - Fase NEXUS-PAY-005+)

Cuando se configure `PEY_API_KEY` en `backend/.env`:

1. Cambiar `get_pey_service()` en `backend/app/api/v1/endpoints/payments.py` para que retorne `PeyAdapter` en lugar de `MockPeyService`

2. `PeyAdapter.create_codi_push()` enviará POST /codi/pn con los datos reales

3. La respuesta de Pey se procesará y `is_simulated` se establecerá en `False`

4. `get_payment_status()` consultará el estado real a Pey en lugar de devolver `"pending"` fijo

5. El frontend mostrará `"Real"` en lugar de `"[Simulado]"` cuando el modo sea real

---

## 6. Validaciones críticas

| Validación | Descripción |
|------------|-------------|
| `phone_number` debe tener exactamente 10 dígitos | Si no, `field_validator` lanza `ValueError` |
| `amount` debe ser > 0 y ≤ 1,000,000 | Si no, `Field(...)` lanza `ValidationError` |
| `expiration` default es 360 segundos (6 min) | Si se provee, debe ser ≥ 360 |
| `numRef` debe coincidir con `^\d{1,7}$` | Si se provee y no coincide, `Field(...)` lanza `ValidationError` |
| `successUrl` y `backUrl` en Payment Links deben ser HTTPS | `field_validator` lanza `ValueError` si no inician con `https://` |

---

## 7. Próximos pasos para integración real

1. Crear `backend/.env` con `PEY_API_KEY=sk_live_...` (sandbox) o `PEY_API_KEY=pk_test_...` (test)
2. Verificar `PEY_BASE_URL` (sandbox: `https://api.sandbox.pey.mx` | production: `https://api.pey.mx`)
3. Configurar `PEY_WEBHOOK_SECRET` para webhook verification
4. Reemplazar `get_pey_service()` en `payments.py` para retornar `PeyAdapter()` cuando haya credenciales
5. Probar `create_codi_push` con credenciales reales (sandbox)
6. Probar `create_payment_link` con credenciales reales
7. Implementar receptor de webhooks `POST /api/v1/webhooks/pey`
8. Probar flujo E2E con credenciales reales (sandbox)
