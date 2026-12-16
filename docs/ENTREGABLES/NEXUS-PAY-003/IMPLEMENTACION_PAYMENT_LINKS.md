# Implementación Payment Links (NEXUS-PAY-003 — Etapa B)

## Endpoint

```
POST https://api.pey.mx/payment-link/create
```

## Body de Solicitud

| Campo | Tipo | Requisito | Descripción |
|-------|------|-----------|-------------|
| `amount` | float | Obligatorio | Importe MXN mayor que 0 |
| `successUrl` | HttpUrl | Obligatorio | URL HTTPS de retorno tras pago exitoso |
| `backUrl` | HttpUrl | Obligatorio | URL HTTPS de retorno al cancelar/regresar |
| `hasTip` | boolean | Opcional | Permitir propina (predeterminado: false) |
| `clientReferenceId` | string | Obligatorio | Referencia personalizada del pedido (máx. 255 chars) |
| `metadata` | dict | Opcional | Pares clave/valor escalares |
| `isMultiplePayments` | boolean | Opcional | Permitir múltiples pagos en el mismo link (predeterminado: false) |

## Respuesta

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | string | ID del Payment Link Pey |
| `url` | string | URL para redirigir al cliente al pago |

## Implementación en Nexus

### 1. Endpoint creado (`POST /api/v1/payments/payment-links`)

Crea un Payment Link asociado a un pedido Nexus y retorna la URL para que el cliente complete el pago.

**Cuerpo de solicitud esperado:**
```json
{
  "amount": 250.0,
  "successUrl": "https://tusitio.com/return/success",
  "backUrl": "https://tusitio.com/return/back",
  "hasTip": false,
  "clientReferenceId": "ORD-001",
  "metadata": {"order_id": "ORD-001", "product": "Producto A"}
}
```

**Respuesta exitosa (201):**
```json
{
  "id": "1",
  "reference": "NEX-ABC123DEF456",
  "payment_link_id": "pl_0357f8bace91",
  "payment_url": "https://sandbox.pey.mx/pay/pl_0357f8bace91",
  "amount": 250.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "payment_link",
  "client_reference_id": "ORD-001",
  "expires_at": "2026-12-20T15:30:00Z",
  "created_at": "2026-12-15T10:00:00Z",
  "is_simulated": false
}
```

### 2. Validaciones

- ✅ `successUrl` y `backUrl` deben ser HTTPS (validado en el esquema Pydantic)
- ✅ `amount` debe ser mayor que 0
- ✅ `clientReferenceId` máximo 255 caracteres
- ✅ Idempotencia mediante idempotency_key
- ✅ URLs de retorno obligatorias y deben ser HTTPS

### 3. Comportamiento del Usuario

- El botón "Continuar al pago" abre la URL de Pey en una nueva pestaña o redirección
- **No se muestra QR** bajo ninguna circunstancia
- El estado muestra: "Pendiente" → "Procesando" → "Confirmado" (cuando webhook arrives)
- La URL de retorno `backUrl` se usa cuando el cliente cancela o regresa sin pagar

### 4. No asumir estado basado en redirección

- ✅ El frontend nunca debe declarar un pedido pagado basándose únicamente en que el usuario fue a la URL de Pey
- ✅ Sólo el backend, al recibir el webhook `payment_link.status_updated` con status `PAID`, debe actualizar el pedido a CONFIRMED
- ✅ Entre "abrir URL" y "recibir webhook", el estado es siempre PENDING o PROCESSING

### 5. Manejo de Errores HTTP

| Código | Significado | Manejo |
|--------|-------------|---------|
| 201 | Created | Payment Link creado y guardado |
| 400 | Bad Request | URLs no HTTPS, datos inválidos |
| 429 | Too Many Requests | Rate limit - retry con backoff |
| 500 | Server Error | Error en API Pey |
| 503 | Service Unavailable | API Pey no disponible |

### 6. Estados del Webhook `payment_link.status_updated`

| Status | Acción en Nexus |
|--------|-----------------|
| `PROCESSING` | Actualizar transacción a estado PROCESSING |
| `PARTIAL` | Registrar pago parcial, mantener PENDING o PROCESSING |
| `PAID` | Verificar importe, actualizar a CONFIRMED si concilia |

### 7. Reconciliación de Importe

Al recibir `PAID`, Nexus verifica:

1. **Suma de transacciones** en el payload debe coincidir con `amount` del pedido (permitir pequeña diferencia por fees)
2. **Moneda** debe ser MXN en todas las transacciones
3. **Si hay sobrepago** (total_paid > amount): registrar como error o cobrar diferencia según política
4. **Si hay subpago** (total_paid < amount): mantener como PROCESSING o PENDING, no confirmar

### 8. No hacer

- ❌ **NUNCA** aceptar la `successUrl` como prueba de pago (solo es donde regresa el usuario después)
- ❌ **NUNCA** generar o mostrar QR code
- ❌ **NUNCA** asumir que `PAID` significa confirmación automática sin verificar el importe
- ❌ Usar la URL de retorno para determinar si el pago fue completado