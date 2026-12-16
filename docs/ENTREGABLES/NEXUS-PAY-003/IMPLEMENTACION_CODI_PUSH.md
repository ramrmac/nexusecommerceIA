# Implementación CoDi Push (NEXUS-PAY-003 — Etapa A)

## Endpoint

```
POST https://api.pey.mx/codi/pn
```

## Body de Solicitud

| Campo | Tipo | Requisito | Descripción |
|-------|------|-----------|-------------|
| `amount` | float | Obligatorio | Importe MXN, mayor que 0 y hasta 1,000,000 |
| `phoneNumber` | string | Obligatorio | Teléfono del pagador de exactamente 10 dígitos |
| `concept` | string | Obligatorio | Concepto del cobro (máx. 100 caracteres) |
| `expiration` | int | Opcional | Segundos hasta expiración, mínimo 360 (predeterminado: 360) |
| `numRef` | string | Opcional | Referencia numérica de hasta 7 dígitos |
| `bankAccountId` | string | Opcional | Cuenta bancaria CoDi habilitada |
| `metadata` | dict | Opcional | Pares clave/valor escalares |

## Respuesta Documentada

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `transactionId` | string | ID de la transacción Pey |
| `codiId` | string | ID del CoDi identificador |

## Implementación en Nexus

### 1. Adaptador Pey (`backend/app/integrations/pey_adapter.py`)

El método `create_codi_push()` realiza la llamada HTTP POST a `/codi/pn` con autenticación Bearer y body formateado según la especificación de Pey.

### 2. Endpoint creado (`POST /api/v1/payments/codi/push`)

Solicita un cobro CoDi Push y crea un registro de transacción en estado PENDING.

**Cuerpo de solicitud esperado:**
```json
{
  "amount": 100.0,
  "phoneNumber": "5512345678",
  "concept": "Compra de producto A",
  "expiration_seconds": 360,
  "num_ref": "123456",
  "metadata": {"order_id": "ORD-001"}
}
```

**Respuesta exitosa (201):**
```json
{
  "id": "1",
  "reference": "NEX-ABC123DEF456",
  "transaction_id": "pey_0357f8bace91",
  "codi_id": "codi_abc123def456",
  "amount": 100.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "codi_push",
  "phone_number": "****5678",
  "concept": "Compra de producto A",
  "expires_at": "2026-12-20T15:30:00Z",
  "created_at": "2026-12-15T10:00:00Z",
  "is_simulated": false
}
```

### 3. Validaciones

- ✅ Teléfono validado: exactamente 10 dígitos (quitar caracteres no numéricos)
- ✅ Importe válido: 0 < amount <= 1,000,000
- ✅ Concepto no vacío, máx. 100 caracteres
- ✅ Expiración mínima 360 segundos
- ✅ numRef máximo 7 dígitos si proporcionado
- ✅ Idempotencia mediante idempotency_key

### 4. Comportamiento del Usuario

- El botón "Solicitar pago" envía el CoDi Push y muestra "Notificación enviada"
- **No se afirma que el pago ya fue realizado**
- El estado muestra: "Solicitud enviada" → "Pendiente" → "Confirmado" (cuando webhook arrives)
- Si el usuario cierra la app sin pagar, la transacción permanece PENDING hasta expirar

### 5. Manejo de Errores HTTP

| Código | Significado | Manejo |
|--------|-------------|---------|
| 201 | Created | Transacción creada y guardada |
| 400 | Bad Request | Datos inválidos (phone, amount, concepto) |
| 429 | Too Many Requests | Rate limit - retry con backoff |
| 500 | Server Error | Error en API Pey - error temporal |
| 503 | Service Unavailable | API Pey no disponible - reintentar después |

### 6. No hacer

- ❌ **NUNCA** generar o mostrar QR code
- ❌ **NUNCA** afirmar que el pago fue confirmado solo por enviar la solicitud
- ❌ **NUNCA** aceptar la redirección del cliente como prueba de pago
- ❌ Generar cadenas `codi://` para simulación de escaneo