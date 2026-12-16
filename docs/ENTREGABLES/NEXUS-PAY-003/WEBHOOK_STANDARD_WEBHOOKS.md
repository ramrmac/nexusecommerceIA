# Webhook Standard Webhooks (NEXUS-PAY-003 — Etapa C)

## Endpoint Compartido

```
POST /api/v1/webhooks/pey
```

Pey permite un webhook por API Key. Los métodos CoDi Push y Payment Links pueden compartir el mismo endpoint.

## Mecanismo Oficial

Standard Webhooks (no HMAC inventado). Documentación:
https://docs.pey.mx/docs/webhooks/introduction/

## Headers de Verificación

| Header | Alias | Descripción |
|--------|-------|-------------|
| `webhook-id` | `X-Webhook-Id` | ID único del webhook (para idempotencia) |
| `webhook-timestamp` | `X-Webhook-Timestamp` | Marca de tiempo en segundos (UTC) |
| `webhook-signature` | `X-Webhook-Signature` | Firma HMAC-SHA256 |

## Cuerpo de la Solicitud

JSON con estructura:

```json
{
  "event_id": "evt-unique-identifier",
  "event_type": "codi.pn.payment_received" | "payment_link.status_updated",
  "timestamp": "2026-12-15T15:30:00Z",
  "data": { ... }
}
```

## Eventos Soportados

### 1. `codi.pn.payment_received` (CoDi Push)

Campos en `data`:

| Campo | Descripción |
|-------|-------------|
| `amount` | Importe pagado |
| `apiKeyId` | ID de la clave API |
| `bankAccountId` | Cuenta bancaria (cuando corresponda) |
| `concept` | Concepto del cobro |
| `datePaid` | Fecha y hora en que se pagó |
| `metadata` | Pares clave/valor |
| `numRef` | Referencia numérica |
| `transactionId` | ID de la transacción Pey |
| `type` | `codi.pn.payment_received` |

### 2. `payment_link.status_updated` (Payment Links)

Campos en `data`:

| Campo | Descripción |
|-------|-------------|
| `apiKeyId` | ID de la clave API |
| `paymentLinkId` | ID del Payment Link Pey |
| `status` | PROCESSING, PARTIAL o PAID |
| `clientReferenceId` | Referencia del pedido |
| `remainingAmount` | Monto pendiente (si aplica) |
| `transactions[]` | Arreglo de transacciones individuales |
| - `transactionId` | ID de la transacción |
| - `paymentMethod` | Método de pago |
| - `datePaid` | Fecha de pago |
| - `amount` | Monto de la transacción |
| - `amountBreakdown` | Desglose de montos |
| - `applicationFee` | Tarifa de aplicación |

## Procesamiento en Nexus

### Paso 1: Verificar Firma Standard Webhooks

1. Obtener `PEY_WEBHOOK_SECRET` desde variables de entorno
2. Construir payload firmado: `webhook_id + "." + webhook_timestamp + "." + payload_crudo`
3. Calcular HMAC-SHA256 con el secret
4. Comparar con `webhook-signature` header (formato: `v1=<signature>`)
5. **Rechazar** si no coinciden

### Paso 2: Validar Marca de Tiempo

1. Convertir `webhook-timestamp` a entero (segundos UTC)
2. Comparar con `datetime.now(timezone.utc).timestamp()`
3. **Rechazar** si `abs(now - timestamp) > 300` (5 minutos - previene replay attacks)
4. **Rechazar** si la marca de tiempo es del futuro

### Paso 3: Verificar Idempotencia

1. Buscar `webhook-id` en la tabla `WebhookEvent` para el workspace
2. **Si existe**: retornar `{"status": "already_processed"}` para permitir reintentos legítimos
3. **Si no existe**: continuar con el procesamiento

### Paso 4: Encontrar Transacción Relacionada

Buscar la transacción local usando uno de los identificadores:

- `transactionId` (para CoDi Push)
- `paymentLinkId` (para Payment Links)
- `clientReferenceId`
- `reference` (campo estándar en la transacción)

### Paso 5: Procesar Evento según Tipo

#### Evento `codi.pn.payment_received`

1. Verificar que `amount` coincida con el importe del pedido (permitir pequeña diferencia)
2. Verificar moneda MXN
3. Verificar `numRef` si está en el metadata del pedido
4. Actualizar transacción a `CONFIRMED`
5. Registrar `confirmed_at = ahora()`
6. Registrar evento en webhook_events para auditoría

#### Evento `payment_link.status_updated`

1. Determinar status: PROCESSING, PARTIAL, o PAID
2. **Solo PAID confirma el pedido** (después de verificación de importe)
3. Para PROCESSING/PARTIAL: actualizar estado pero no Confirm
4. Extraer `transactionId`s de las transacciones individuales
5. Actualizar `provider_response` y `provider_payment_link_id`

### Paso 6: Respuesta Final

Responder HTTP 200 para permitir reintentos legítimos de Pey.

**No responder 202 o 204** que impida reintentos.

## Manejo de Casos Específicos

### Webhook Duplicado

- Si el `event_id` ya fue procesado, retornar `{"status": "already_processed"}` con HTTP 200
- Esto permite que Pey reintente automáticamente sin perder eventos

### Firma Inválida

- HTTP 401 con detalle "Invalid webhook signature"
- Registrar webhook_event con `signature_valid = False`
- No procesar el evento

### Marca de Tiempo Fuera de Ventana

- HTTP 401 con detalle "Invalid timestamp"
- Registrar webhook_event con `timestamp_valid = False`
- No procesar el evento

### Evento de Otro Tipo

- Registrar como `IGNORED` en webhook_events
- Retornar `{"status": "processed"}` sin actualizar transacciones

## Seguridad

- ✅ Nunca exponer `PEY_WEBHOOK_SECRET` en frontend, logs o respuestas HTTP
- ✅ El secreto debe leerse exclusivamente desde variables de entorno del backend
- ✅ Usar Standard Webhooks oficial, no implementar HMAC personalizado
- ✅ Validar tanto firma como timestamp (protección contra replay)
- ✅ Usar `webhook-id` para idempotencia (evitar procesamiento doble)
- ✅ Rechazar firmas inválidas en lugar de aceptar por "casi correcto"

## Registro (Logging)

Registrar para cada webhook:

- `event_id`
- `event_type`
- `webhook_id` (para idempotencia)
- `signature_valid` (True/False)
- `timestamp_valid` (True/False)
- `transaction_id` encontrado o NULL
- `status` final (processed, duplicate, ignored, failed)