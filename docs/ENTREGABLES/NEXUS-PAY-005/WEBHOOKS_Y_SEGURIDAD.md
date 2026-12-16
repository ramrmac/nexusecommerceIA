# WEBHOOKS Y SEGURIDAD — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  
**Estado:** Pendiente de implementación — receptor HTTP pending  

---

## 1. Contexto y necesidad

Actualmente, el sistema no tiene un endpoint receptor para los webhooks oficiales de Pey. Los webhooks son la forma en que Pey notifica al sistema sobre el estado de los pagos (pago confirmado, fallido, etc.).

Sin un receptor, las transacciones quedan en estado `pending` hasta que alguien consulte manualmente el estado. Esto es crítico para que el sistema marque automáticamente los pagos como `confirmed` cuando el cliente realmente paga.

---

## 2. Documentación oficial de Pey

Fuentes de referencia:

- https://docs.pey.mx/docs/webhooks/introduction/
- https://docs.pey.mx/docs/api/create-push-notification/
- https://docs.pey.mx/docs/api/create-payment-link/

### 2.1 Tipos de eventos oficiales

| Tipo de evento | Descripción cuándo se dispara |
|----------------|------------------------------|
| `codi.pn.payment_received` | Cuando un pago CoDi Push es recibido exitosamente |
| `payment_link.status_updated` | Cuando el estado de un Payment Link cambia (ej.: pending → paid) |

### 2.2 Headers de Standard Webhooks

Pey envía estos tres headers HTTP obligatorios:

| Header | Descripción |
|--------|-------------|
| `webhook-id` | Identificador único del webhook |
| `webhook-timestamp` | Marca de tiempo en formato Unix timestamp |
| `webhook-signature` | Firma HMAC-SHA256 del payload |

### 2.3 Firma y validación

La firma se calcula sobre el payload crudo (body de la petición) usando:

```
signed_payload = f"{webhook_id}.{webhook_timestamp}.".encode() + payload

expected_signature = hmac.new(
    PEY_WEBHOOK_SECRET.encode(),
    signed_payload,
    hashlib.sha256
).hexdigest()

# El header webhook-signature tiene formato: "v1=<signature>"
# Extraer el v1 signature:
sig_parts = webhook_signature.split(",")
v1_signature = None
for part in sig_parts:
    if part.startswith("v1="):
        v1_signature = part[3:]
        break

# Comparar firmas usando comparison seguro (time-safe):
if not hmac.compare_digest(expected_signature, v1_signature):
    # Firmas no coinciden → rechazar webhook
```

**Tolerancia de tiempo:** El timestamp no debe diferir más de 5 minutos del tiempo actual (`abs(now - timestamp) > 300` → rechazar por "timestamp muy antiguo o en futuro").

---

## 2.3 Estructura del payload

El payload es el body JSON crudo de la petición POST. Ejemplo de payload para `codi.pn.payment_received`:

```json
{
  "event_type": "codi.pn.payment_received",
  "data": {
    "transaction_id": "pey_XXXXXXXX",
    "amount": 500.0,
    "currency": "MXN",
    "status": "confirmed",
    "reference": "NEX-XXXXXXX",
    "...": "otros datos"
  }
```

---

## 3. Receptor HTTP propuesto

### 3.1 Ruta recomendada

```
POST /api/v1/webhooks/pey
```

**NOTA:** Esta ruta no requiere necesariamente el JWT de usuario de Nexus, ya que el contrato oficial de Pey usa su propia autenticación basada en firma HMAC con `PEY_WEBHOOK_SECRET`. Sin embargo, para consistencia con la arquitectura actual, se puede mantener la protección JWT o crear una política de autenticación mixta.

### 3.2 Política de autenticación

Opción A (recomendada por contrato oficial):

- **No** exigir `Authorization: Bearer <jwt>` si el contrato oficial de Pey no lo contempla
- Exigir únicamente la validación de firma HMAC con `PEY_WEBHOOK_SECRET`

Opción B (consistencia con arquitectura actual):

- Exigir `Authorization: Bearer <jwt>` además de la firma HMAC
- Esto añade una capa extra de seguridad pero requiere que Pey transporte el JWT (lo cual puede no ser compatible con el contrato oficial)

**Recomendación:** Usar la **Opción A** (solo firma HMAC) para compatibilidad con la documentación oficial de Pey.

### 3.3 Estructura del receptor

```python
@router.post("/webhooks/pey")
async def pey_webhook(request: Request,
                      db: AsyncSession = Depends(get_db)):
    """
    Receptor de webhooks oficiales de Pey.
    
    Seguridad:
    - Validar firma HMAC-SHA256 con PEY_WEBHOOK_SECRET
    - Validar timestamp (tolerancia 5 min)
    - Validar estructura del payload
    - Procesar idempotencia
    - Actualizar transacción y pedido
    """
    # 1. Obtener headers
    webhook_id = request.headers.get("webhook-id")
    webhook_timestamp = request.headers.get("webhook-timestamp")
    webhook_signature = request.headers.get("webhook-signature")
    
    # 2. Validar firma
    from app.core.security import verify_webhook_signature  # pending implementación
    
    # 2.1 Calcular firma esperada
    payload = await request.body()
    is_valid = verify_webhook_signature(
        payload=payload,
        webhook_id=webhook_id,
        webhook_timestamp=webhook_timestamp,
        webhook_signature=webhook_signature,
        webhook_secret=settings.PEY_WEBHOOK_SECRET,
    )
    
    if not is_valid:
        raise HTTPException(400, "Firma de webhook inválida")
    
    # 3. Validar timestamp
    try:
        timestamp = int(webhook_timestamp)
    except ValueError:
        raise HTTPException(400, "Timestamp inválido")
    
    now = int(datetime.now(timezone.utc).timestamp())
    if abs(now - timestamp) > 300:  # 5 minutos
        raise HTTPException(400, "Timestamp muy antiguo o en futuro")
    
    # 3.1 Procesar idempotencia
    event_type = ... # extraer del payload
    event_id = ... # extraer del payload
    
    existing = await db.execute(
        select(WebhookEvent).where(WebhookEvent.event_id == event_id)
    )
    if existing.scalar_one_or_none():
        # Ya fue procesado → responder exitosamente sin duplicar trabajo
        return {"status": "ok", "duplicated": True}
    
    # 3.2 Parsear payload
    data = json.loads(payload)
    event_type = data.get("event_type")
    data_payload = data.get("data", {})
    
    # 3.2 Buscar transacción asociada
    transaction_ref = data_payload.get("reference") or data_payload.get("transaction_id")
    
    transaction = await db.execute(
        select(Transaction).where(Transaction.reference == transaction_ref)
    )
    transaction = transaction.scalar_one_or_none()
    
    if not transaction:
        # Evento para una transacción que no existe → registrar igualmente
        # pero no actualizar nada
        wh_event = WebhookEvent(
            event_id=event_id,
            event_type=event_type,
            payload=data,
            status=WebhookEventStatus.RECEIVED,
            error_message="Transacción no encontrada",
        )
        db.add(wh_event)
        await db.commit()
        return {"status": "received", "reason": "transaction_not_found"}
    
    # 3.3 Procesar según tipo de evento
    if event_type == "codi.pn.payment_received":
        # Actualizar transacción a confirmed
        transaction.status = TransactionStatus.CONFIRMED
        transaction.confirmed_at = datetime.utcnow()
        transaction.provider_response = {"webhook_event_id": wh_event.event_id}
        db.add(wh_event)
        await db.commit()
        
        # Opcional: actualizar pedido asociado
        # pedido.status = "paid"
        # pedido.paid_at = ahora
        
    elif event_type == "payment_link.status_updated":
        nuevo_estado = data_payload.get("status")
        if nuevo_estado == "paid":
            transaction.status = TransactionStatus.CONFIRMED
            transaction.confirmed_at = datetime.utcnow()
        elif nuevo_estado == "failed":
            transaction.status = TransactionStatus.FAILED
            transaction.failed_at = datetime.utcnow()
        # ... otros estados
        
        db.add(wh_event)
        await db.commit()
    
    # 4. Responder exitosamente
    return {"status": "ok", "processed": True}
```

---

## 3. Seguridad y protección

### 4.1 Firma HMAC-SHA256

El secreto compartido `PEY_WEBHOOK_SECRET` debe mantenerse en secreto y nunca exponerse en el frontend ni en logs.

```python
import hmac
import hashlib

def verify_webhook_signature(payload: bytes,
                              webhook_id: str,
                              webhook_timestamp: str,
                              webhook_signature: str,
                              webhook_secret: str) -> bool:
    # Construct the signed payload
    signed_payload = f"{webhook_id}.{webhook_timestamp}.".encode() + payload
    
    expected_signature = hmac.new(
        webhook_secret.encode(),
        signed_payload,
        hashlib.sha256
    ).hexdigest()
    
    # Parse the received signature
    sig_parts = webhook_signature.split(",")
    v1_signature = None
    for part in sig_parts:
        if part.startswith("v1="):
            v1_signature = part[3:]
            break
    
    if not v1_signature:
        return False
    
    # Time-safe comparison
    return hmac.compare_digest(expected_signature, v1_signature)
```

### 4.2 Protecciones adicionales

- **Timestamp vencido:** Si `abs(now - timestamp) > 300` (5 minutos), rechazar webhook
- **Evento duplicado:** Verificar si `event_id` ya fue procesado → responder `ok` sin volver a procesar
- **Payload inválido:** Si el JSON no tiene la estructura esperada → rechazar con 400
- **Eventos fuera de orden:** No asumir que los eventos llegan en orden cronológico
- **Cuerpo vacío o nulo:** Rechazar con 400

---

## 5. Flujo completo de un webhook confirmado

```
1. Pey envía POST /api/v1/webhooks/pey con:
   - Headers: webhook-id, webhook-timestamp, webhook-signature
   - Body: JSON con event_type y data

2. Backend recibe y válida:
   a. Firma HMAC-SHA256 ✓
   b. Timestamp dentro de 5 min ✓
   c. Evento no duplicado ✓
   
3. Backend procesa según tipo:
   - codi.pn.payment_received → transaction.status = confirmed
   - payment_link.status_updated → transaction.status = confirmed/failed según dato

4. Backend registra WebhookEvent:
   - event_id, event_type, payload, status=validated
   - transaction asociado, timestamps

5. Backend responde 200 OK a Pey

6. Pey considera el webhook procesado y deja de reenviarlo
```

---

## 5. Próximos pasos

1. Crear endpoint `POST /api/v1/webhooks/pey` en `backend/app/api/v1/endpoints/payments.py`
2. Implementar `verify_webhook_signature()` con la lógica HMAC-SHA256
3. Configurar `PEY_WEBHOOK_SECRET` en `backend/.env`
4. Probar con eventos de prueba (sandbox de Pey)
5. Probar con eventos reales cuando esté integrado Pey

---

## 6. Estructura de WebhookEvent en base de datos

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `event_id` | String (unique) | Identificador único del evento |
| `event_type` | String | `codi.pn.payment_received` o `payment_link.status_updated` |
| `payload` | JSON | Body completo de la petición POST |
| `status` | Enum (received/validated/processed/failed/duplicate/ignored) | Estado de procesamiento |
| `signature` | String (nullable) | Firma HMAC recibida |
| `signature_valid` | Boolean | ¿La firma fue verificada? |
| `timestamp_valid` | Boolean | ¿El timestamp estuvo dentro de la tolerancia? |
| `error_message` | String (nullable) | Descripción si falló validación |
| `received_at` | DateTime | Cuándo llegó el webhook |
| `processed_at` | DateTime (nullable) | Cuándo fue procesado |
| `retry_count` | Integer (default: 0) | Intentos de reenvío |
| `max_retries` | Integer (default: 3) | Intentos máximos antes de darse por vencido |
| `transaction_id` | UUID (nullable) | FK a Transaction si fue asociado |
| `workspace_id` | UUID (FK a Workspace) | Contexto multi-tenant |

---

## 6. Próximos pasos posteriores a webhook

1. **Actualizar transacción:** `status = confirmed`, `confirmed_at = ahora`
2. **Actualizar pedido:** `status = paid`, `paid_at = ahora`, `paid_amount = importe`
3. **Registrar movimiento:** Agregar entrada en ledger/contabilidad
4. **Notificar al usuario:** Email/SMS de confirmación de pago
5. **Actualizar dashboard:** Refrescar indicadores de "pagos confirmados"
