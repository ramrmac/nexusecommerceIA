# Inventario Pey/CoDi — NEXUS-PAY-001

**Fecha:** 2026-12-15  
**Alcance:** Inventario exhaustivo de archivos, configuraciones, endpoints y documentación relacionados con Pey/CoDi en el repositorio Nexus.

---

## 1. Archivos de Código Backend

### Modelos
| Archivo | Líneas | Entidades | Estado |
|---------|--------|-----------|--------|
| `backend/app/models/payment.py` | 9934 B (~220 líneas) | Transaction, WebhookEvent, Reconciliation | ✅ Completo |

### Endpoints
| Archivo | Líneas | Endpoints | Montado |
|---------|--------|-----------|---------|
| `backend/app/api/v1/endpoints/payments.py` | 20386 B (~560 líneas) | 5 endpoints REST | ✅ `/payments` |
| `backend/app/api/v1/endpoints/webhooks.py` | 10634 B (~320 líneas) | 3 endpoints (pey, affiliate, test) | ✅ `/webhooks` |

### Servicios
| Archivo | Tipo | Estado |
|---------|------|--------|
| `MockPeyService` (en `payments.py`) | Clase mock inline | ✅ Funcional para dev |
| `get_pey_service()` (en `payments.py`) | Factory function | ✅ Retorna Mock |

### Configuración
| Archivo | Variables Pey/CoDi | Estado |
|---------|-------------------|--------|
| `backend/app/core/config.py` | 6 variables (`PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_SANDBOX`, `PEY_BASE_URL`, `PEY_WEBHOOK_SECRET`) | ✅ Definidas, todas `None` |

### Router
| Archivo | Montaje |
|---------|---------|
| `backend/app/api/v1/router.py` | ✅ `payments.router` en `/payments`, `webhooks.router` en `/webhooks` |

---

## 2. Archivos de Código Frontend

### Rutas (App.tsx)
| Ruta | Componente | Existe |
|------|------------|--------|
| `/payments` | `Pages.Payments` | ❌ No |
| `/payments/transactions` | `Pages.Transactions` | ❌ No |
| `/payments/webhooks` | `Pages.Webhooks` | ❌ No |
| `/payments/reconciliation` | `Pages.Reconciliation` | ❌ No |

### API Client (`src/services/apiClient.ts`)
| Método | Endpoint | Tipo Retorno |
|--------|----------|--------------|
| `payments.getTransactions()` | GET `/payments/transactions` | `PaginatedResponse<Transaction>` |
| `payments.getTransaction(id)` | GET `/payments/transactions/{id}` | `Transaction` |
| `payments.getWebhooks()` | GET `/payments/webhooks` | `PaginatedResponse<WebhookEvent>` |
| `payments.reconcile()` | POST `/payments/reconcile` | `ReconciliationRecord` |
| `payments.getConnections()` | GET `/payments/connections` | `PaymentConnection[]` |
| `payments.testConnection(id)` | POST `/payments/connections/{id}/test` | `void` |

**Nota:** Los métodos `createCobro`, `getCobroStatus` NO están definidos en apiClient.

### Types (`src/types/index.ts`)
| Tipo | Campos Clave |
|------|--------------|
| `PaymentProvider` | `'pey' \| 'codi' \| 'affiliate_network' \| ...` |
| `TransactionStatus` | `'pending' \| 'processing' \| 'confirmed' \| 'failed' \| 'expired' \| 'refunded' \| 'disputed' \| 'cancelled'` |
| `TransactionOrigin` | `'direct_sale' \| 'affiliate_commission' \| 'subscription' \| 'refund' \| 'chargeback'` |
| `Transaction` | id, reference, external_id, amount, currency, status, provider, origin, qr_code_url, qr_code_data, payment_url, expires_at, customer_*, merchant_*, affiliate_*, tracking_id, confirmed_at, fee_*, provider_response |
| `WebhookEvent` | id, event_id, event_type, provider, payload, signature_valid, timestamp_valid, status, transaction_id |
| `PaymentConnection` | id, name, provider, is_active, is_sandbox, credentials (encrypted), webhook_url |

### Componentes UI
| Componente | Uso en Pagos | Estado |
|------------|--------------|--------|
| `KpiCard` | Métricas dashboard | ✅ Disponible |
| `DataTable` | Listar transacciones | ✅ Disponible |
| `DetailDrawer` | Detalle transacción | ✅ Disponible |
| `StatusBadge` | Estado transacción | ✅ Disponible |
| `InsightCard` | Insights pagos | ✅ Disponible |
| `LineChartComponent` | Gráficos temporal | ✅ Disponible |

---

## 3. Base de Datos (Modelos SQLAlchemy)

### Tablas Principales
| Tabla | Modelo | Índices Clave |
|-------|--------|---------------|
| `transactions` | Transaction | `reference` (unique), `external_id`, `workspace_id+status`, `workspace_id+origin`, `idempotency_key` (unique) |
| `webhook_events` | WebhookEvent | `event_id` (unique), `workspace_id+status`, `provider+event_type` |
| `reconciliations` | Reconciliation | `workspace_id`, `internal_transaction_id`, `external_transaction_id` |

### Enums Definidos
| Enum | Valores |
|------|---------|
| `TransactionOrigin` | AFFILIATE, DIRECT_SALE, MANUAL |
| `TransactionStatus` | PENDING, PROCESSING, CONFIRMED, FAILED, EXPIRED, REFUNDED, DISPUTED, CANCELLED |
| `PaymentProvider` | PEY, CODI, STRIPE, MERCADO_PAGO, PAYPAL, MANUAL |
| `WebhookEventStatus` | RECEIVED, VALIDATED, PROCESSING, PROCESSED, FAILED, DUPLICATE, IGNORED |
| `ReconciliationStatus` | PENDING, MATCHED, PARTIAL, MISMATCH, MANUAL_REVIEW, RESOLVED |

---

## 4. Documentación Existente

| Archivo | Estado | Contenido Pey/CoDi |
|---------|--------|-------------------|
| `docs/04_INTEGRACIONES/PEY_CODI.md` | ✅ Completo | Estado real, qué está/no implementado, próximos pasos |
| `docs/04_INTEGRACIONES/MATRIZ_PROVEEDORES.md` | ✅ Completo | Pey/CoDi en `INVESTIGADA`, requiere verificación |
| `docs/04_INTEGRACIONES/WEBHOOKS.md` | ✅ Completo | Webhook Pey definido, no montado en NEXUS-004, montado en NEXUS-005 |
| `docs/02_ARQUITECTURA/CONTRATOS_API.md` | ✅ Existe | Referencia endpoints payments |
| `docs/ENTREGABLES/NEXUS-004/INFORME_FINAL_NEXUS_004.md` | ✅ Completo | Pey/CoDi: NO_IMPLEMENTADA |
| `docs/ENTREGABLES/NEXUS-005/ARQUITECTURA_COMERCIAL.md` | ✅ Completo | Separación circuitos, adapter pattern |

---

## 5. Variables de Entorno (.env)

### Actual (.env)
```bash
# Solo variables VITE_* (frontend)
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true
```

### Faltantes para Pey/CoDi (config.py espera estas)
```bash
# Pey/CoDi - TODAS None actualmente
PEY_API_KEY=
PEY_API_SECRET=
PEY_MERCHANT_ID=
PEY_SANDBOX=true
PEY_BASE_URL=https://api.sandbox.pey.mx
PEY_WEBHOOK_SECRET=
```

---

## 6. Tests

| Archivo | Tests Pey/CoDi | Estado |
|---------|----------------|--------|
| `backend/tests/test_webhooks.py` | 2 tests (webhook genérico, idempotencia) | ✅ Passing |
| `backend/tests/test_payments.py` | **NO EXISTE** | ❌ Faltante |

### Cobertura Actual
- Webhook Pey: recepción, idempotencia por `event_id`, campos obligatorios
- Pagos: **0 tests** (crear cobro, consultar estado, listar, conciliación)

---

## 7. Mock Service (MockPeyService)

### Ubicación: `backend/app/api/v1/endpoints/payments.py` (líneas ~120-160)

```python
class MockPeyService:
    @staticmethod
    async def create_payment(amount, currency, reference, expires_in_minutes=30):
        return {
            "external_id": f"pey_{uuid.uuid4().hex[:12]}",
            "qr_code_url": f"https://api.sandbox.pey.mx/qr/{reference}",
            "qr_code_data": f"codi://pay?amount={amount}&currency={currency}&reference={reference}",
            "payment_url": f"https://sandbox.pey.mx/pay/{reference}",
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)).isoformat(),
        }

    @staticmethod
    async def get_payment_status(external_id: str):
        return {"status": random.choice(["pending", "confirmed", "failed", "expired"])}

    @staticmethod
    def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
```

### Limitaciones Mock
- No valida parámetros de entrada
- `get_payment_status` retorna aleatorio (no determinista para tests)
- QR CoDi format inferido, no confirmado
- No simula errores de red, timeouts, rate limiting
- No implementa CoDi (Banco México) separado

---

## 8. Webhook Pey — Especificación Actual

### Endpoint: `POST /api/v1/webhooks/pey`

**Headers Requeridos:**
- `X-Pey-Signature`: HMAC-SHA256 del body con `PEY_WEBHOOK_SECRET`
- `X-Pey-Timestamp`: ISO8601 timestamp (validado ±5 min anti-replay)

**Payload Esperado:**
```json
{
  "event_id": "evt_unique_123",
  "event_type": "payment.confirmed|payment.failed|payment.expired|payment.refunded|payment.cancelled",
  "timestamp": "2026-12-15T10:30:00Z",
  "data": {
    "reference": "NEX-ABC123",
    "amount": 100.0,
    "status": "confirmed",
    "transaction_id": "pey_txn_456"
  }
}
```

**Validaciones Implementadas:**
1. JSON válido
2. `event_id` y `event_type` obligatorios
3. Idempotencia: `event_id` único por workspace (ya procesado → 200 "already_processed")
4. HMAC-SHA256 signature válida (si `PEY_WEBHOOK_SECRET` configurado)
5. Timestamp ±300 segundos de ahora
6. Busca `Transaction` por `reference` o `merchant_reference` en `data`
7. Actualiza `Transaction.status` según `event_type`

**Respuestas:**
- 200: `{"status": "processed", "event_id": "..."}` o `{"status": "already_processed", ...}`
- 400: JSON inválido o campos faltantes
- 401: Firma inválida o timestamp expirado
- 500: Error interno (registrado en webhook_event)

---

## 9. Bugs y Issues Identificados

| # | Archivo | Línea | Issue | Severidad |
|---|---------|-------|-------|-----------|
| 1 | `payments.py` | 293 | `datetime` no importado a nivel módulo → `NameError` en `create_cobro` | **Crítico** |
| 2 | `payments.py` | ~120 | `MockPeyService.get_payment_status` usa `random.choice` → tests no deterministas | Media |
| 3 | `webhooks.py` | ~80 | Workspace resuelto tomando primer usuario (hardcoded) → no escala multi-org | Media |
| 4 | Frontend | N/A | Páginas `/payments/*` no existen (routing sí) | Alta |
| 5 | `apiClient.ts` | N/A | Faltan métodos `createCobro`, `getCobroStatus` | Alta |

---

## 10. Resumen de Inventario

| Categoría | Completitud | Comentario |
|-----------|-------------|------------|
| Modelos BD | 100% | Transaction, WebhookEvent, Reconciliation completos |
| Endpoints REST | 100% | 5 endpoints payments + 3 webhooks montados |
| Validación Webhook | 90% | HMAC, timestamp, idempotencia OK; falta multi-org real |
| Mock Service | 70% | Funcional para dev, no determinista, sin CoDi |
| Configuración | 100% | Variables definidas, valores None |
| Frontend Types | 90% | Types completos, apiClient incompleto |
| Frontend Pages | 0% | Routing definido, 0 componentes |
| Tests | 20% | Solo webhook genérico; 0 tests payments |
| Documentación | 80% | PEY_CODI.md, MATRIZ_PROVEEDORES.md, WEBHOOKS.md |

---

**Conclusión:** La infraestructura técnica está **completa al 85%**. El bloqueo principal son **credenciales Pey/CoDi** y **documentación oficial** para implementar el adaptador real. El bug crítico del `datetime` import debe corregirse antes de cualquier test de integración.