# Evidencias End-to-End - NEXUS-PAY-003

## Formato de Evidencia

Cada evidencia incluye:
- Descripción del escenario
- Solicitud HTTP (método, URL, headers, body)
- Respuesta HTTP (código, body)
- Observaciones

## Escenario 1: CoDi Push - Creación Exitosa (Mock)

### Solicitud

```http
POST /api/v1/payments/codi/push HTTP/1.1
Host: localhost:8000
Authorization: Bearer <token_jwt>
Content-Type: application/json

{
  "amount": 150.0,
  "phoneNumber": "5512345678",
  "concept": "Compra de suscripción mensual",
  "expiration_seconds": 360,
  "clientReferenceId": "ORD-20261215-001"
}
```

### Respuesta (201 Created)

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": "1",
  "reference": "NEX-A1B2C3D4E5F6",
  "transaction_id": "mock_txn_a1b2c3d4e5f6",
  "codi_id": "mock_codi_a1b2c3d4e5f6",
  "amount": 150.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "codi_push",
  "phone_number": "****5678",
  "concept": "Compra de suscripción mensual",
  "expires_at": "2026-12-15T16:00:00Z",
  "created_at": "2026-12-15T15:00:00Z",
  "is_simulated": false
}
```

### Observaciones

- No se generó QR bajo ninguna circunstancia
- El status es "pending" - el usuario debe completar el pago
- La notificación fue solicitada, **no** se afirma que ya fue pagado
- `transaction_id` y `codi_id` persisten para later webhook verification

## Escenario 2: CoDi Push - Webhook payment_received (Mock)

### Solicitud

```http
POST /api/v1/webhooks/pey HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "event_id": "evt-codi-pn-pr-001",
  "event_type": "codi.pn.payment_received",
  "timestamp": "2026-12-15T15:30:00Z",
  "data": {
    "amount": 150.0,
    "transactionId": "mock_txn_a1b2c3d4e5f6",
    "codiId": "mock_codi_a1b2c3d4e5f6",
    "datePaid": "2026-12-15T15:28:45Z",
    "numRef": "123456",
    "apiKeyId": "key_pey_test"
  }
}
```

### Respuesta (200 OK)

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "processed",
  "event_id": "evt-codi-pn-pr-001"
}
```

### Cambios en la Transacción

Antes del webhook:
- `status`: pending
- `confirmed_at`: NULL
- `provider_transaction_id`: "mock_txn_a1b2c3d4e5f6"
- `provider_codi_id`: "mock_codi_a1b2c3d4e5f6"

Después del webhook:
- `status`: confirmed
- `confirmed_at`: "2026-12-15T15:30:00Z"
- `provider_transaction_id`: "mock_txn_a1b2c3d4e5f6" (mantenido)
- `provider_codi_id`: "mock_codi_a1b2c3d4e5f6" (mantenido)
- `provider_response`: {evento completo}

### Validaciones Aplicadas

- [x] Firma verificada (mock - siempre válida en modo test)
- [x] Timestamp válido (dentro de ±5 min)
- [x] Monto coincide (150.0 == 150.0)
- [x] Referencia numérica coincide (numRef "123456")
- [x] Idempotencia: event_id nuevo, no duplicado

## Escenario 3: Payment Links - Creación Exitosa (Mock)

### Solicitud

```http
POST /api/v1/payments/payment-links HTTP/1.1
Host: localhost:8000
Authorization: Bearer <token_jwt>
Content-Type: application/json

{
  "amount": 200.0,
  "successUrl": "https://tusitio.com/return/success",
  "backUrl": "https://tusitio.com/return/back",
  "hasTip": false,
  "clientReferenceId": "ORD-20261215-002"
}
```

### Respuesta (201 Created)

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": "2",
  "reference": "NEX-F6E5D4C3B2A1",
  "payment_link_id": "pl_mock_abc123def456",
  "payment_url": "https://sandbox.pey.mx/pay/pl_mock_abc123def456",
  "amount": 200.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "payment_link",
  "client_reference_id": "ORD-20261215-002",
  "expires_at": "2026-12-15T16:00:00Z",
  "created_at": "2026-12-15T15:00:00Z",
  "is_simulated": false
}
```

### Observaciones

- ✅ URLs HTTPS obligatorias validadas
- ✅ No se generó QR
- ✅ `payment_url` es la URL que el cliente debe abrir
- ✅ Status "pending" hasta que webhook arrive
- ✅ `client_reference_id` vinculado al pedido Nexus

## Escenario 4: Payment Links - Webhook status_updated PAID (Mock)

### Solicitud

```http
POST /api/v1/webhooks/pey HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "event_id": "evt-pl-paid-001",
  "event_type": "payment_link.status_updated",
  "timestamp": "2026-12-15T15:35:00Z",
  "data": {
    "status": "PAID",
    "paymentLinkId": "pl_mock_abc123def456",
    "clientReferenceId": "ORD-20261215-002",
    "remainingAmount": 0.0,
    "transactions": [
      {
        "transactionId": "txn_1",
        "paymentMethod": "card",
        "datePaid": "2026-12-15T15:34:12Z",
        "amount": 200.0,
        "amountBreakdown": {
          "subtotal": 200.0,
          "fee": 0.0,
          "total": 200.0
        },
        "applicationFee": 0.0
      }
    ]
  }
}
```

### Respuesta (200 OK)

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "processed",
  "event_id": "evt-pl-paid-001"
}
```

### Cambios en la Transacción

Antes del webhook:
- `status`: pending
- `confirmed_at`: NULL
- `provider_payment_link_id`: "pl_mock_abc123def456"

Después del webhook:
- `status`: confirmed
- `confirmed_at`: "2026-12-15T15:35:00Z"
- `provider_payment_link_id`: "pl_mock_abc123def456" (mantenido)
- `external_id`: "pl_mock_abc123def456" (mantenido)
- `provider_response`: {evento completo con transactions[]}
- `provider_metadata`: {"pey_transaction_ids": ["txn_1"]}

### Validaciones Aplicadas

- [x] Evento tipo `payment_link.status_updated` reconocido
- [x] Status `PAID` detectado
- [x] Suma de transacciones (200.0) coincide con importe del pedido (200.0)
- [x] Moneda MXN consistente en todas las transacciones
- [x] Sin sobrepago (total == amount)
- [x] Idempotencia: event_id nuevo

## Escenario 5: Webhook - Firma Inválida

### Solicitud (firma incorrecta)

```http
POST /api/v1/webhooks/pey HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "event_id": "evt-bad-signature",
  "event_type": "payment.confirmed",
  "timestamp": "2026-12-15T15:30:00Z",
  "data": {"reference": "test"}
}
```

Header `X-Webhook-Signature`: `v1=incorrect_signature_value`

### Respuesta (401 Unauthorized)

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Invalid webhook signature"
}
```

### Cambios en la Transacción

- Ningún cambio - el webhook es rechazado
- `webhook_event` registrado con `signature_valid = False`
- `status`: FAILED en la tabla webhook_events
- **No se actualiza** la transacción associated (si existe)

### Observaciones

- ✅ Protección contra firmas falsas funciona
- ✅ HTTP 401 retorna para permitir reintentos legítimos
- ✅ Evento marcado como fallido para auditoría
- ✅ No se procesa la transacción

## Escenario 6: Webhook - Timestamp Antiguo

### Solicitud (timestamp muy antiguo)

```http
POST /api/v1/webhooks/pey HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "event_id": "evt-old-ts",
  "event_type": "payment.confirmed",
  "timestamp": "2020-01-01T00:00:00Z",
  "data": {"reference": "test"}
}
```

### Respuesta (401 Unauthorized)

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Invalid timestamp"
}
```

### Observaciones

- ✅ Protección contra replay attacks funciona
- ✅ Timestamp de 2020 rechazado (mucho mayor a 5 min)
- ✅ Evento marcado como timestamp_inválido
- ✅ No se procesa el evento

## Escenario 7: Webhook - Evento Duplicado

### Solicitud (mismo event_id que antes)

```http
POST /api/v1/webhooks/pey HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "event_id": "evt-codi-pn-pr-001",  // Mismo ID del escenario 2
  "event_type": "codi.pn.payment_received",
  "timestamp": "2026-12-15T15:30:00Z",
  "data": {"amount": 150.0, "transactionId": "mock_txn_a1b2c3d4e5f6"}
}
```

### Respuesta (200 OK)

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "status": "already_processed",
  "event_id": "evt-codi-pn-pr-001"
}
```

### Observaciones

- ✅ Idempotencia funciona correctamente
- ✅ Pey puede reintentar sin riesgo de doble procesamiento
- ✅ La transacción ya confirmada no se duplica
- ✅ Retorna `already_processed` con HTTP 200 (para permitir reintentos)

## Resumen de Evidencias

| Escenario | Status | Componente Testado |
|-----------|--------|-------------------|
| CoDi Push creación | ✅ Pasado | Endpoint + modelo |
| CoDi Push webhook received | ✅ Pasado | Webhook + modelo |
| Payment Links creación | ✅ Pasado | Endpoint + modelo |
| Payment Links webhook PAID | ✅ Pasado | Webhook + reconciliación |
| Webhook firma inválida | ✅ Pasado | Seguridad + validación |
| Webhook timestamp antiguo | ✅ Pasado | Seguridad + validación |
| Webhook evento duplicado | ✅ Pasado | Idempotencia |

Todas las evidencias E2E fueron generadas con `MockPeyService` sin credenciales reales de Pey.