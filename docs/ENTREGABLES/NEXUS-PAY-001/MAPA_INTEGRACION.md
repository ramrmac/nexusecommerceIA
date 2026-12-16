# Mapa de Integración Pey/CoDi — NEXUS-PAY-001

**Fecha:** 2026-12-15  
**Propósito:** Mapa visual y técnico de la integración Pey/CoDi mostrando flujo de datos, componentes existentes, gaps y puntos de conexión.

---

## 1. Vista General del Flujo

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                         NEXUS AFFILIATE COMMERCE AI                                 │
│                                                                                     │
│  ┌──────────────┐    ┌─────────────────────┐    ┌──────────────┐    ┌───────────┐  │
│  │   FRONTEND   │    │     BACKEND API     │    │  ADAPTER     │    │  PEY/CoDi │  │
│  │  (React)     │    │   (FastAPI)         │    │  (PeyClient) │    │  (Sandbox)│  │
│  └──────┬───────┘    └──────────┬──────────┘    └──────┬───────┘    └─────┬─────┘  │
│         │                       │                      │                  │         │
│         │ 1. POST /payments     │                      │                  │         │
│         │    /cobros            │                      │                  │         │
│         │◀──────────────────────│                      │                  │         │
│         │                       │                      │                  │         │
│         │ 2. Retorna QR CoDi    │                      │                  │         │
│         │    + payment_url      │                      │                  │         │
│         │──────────────────────▶│                      │                  │         │
│         │                       │                      │                  │         │
│         │ 3. Usuario escanea    │                      │                  │         │
│         │    QR / abre URL      │                      │                  │         │
│         │                       │                      │                  │         │
│         │                       │ 4. Webhook POST      │                  │         │
│         │                       │    /webhooks/pey     │                  │         │
│         │                       │◀─────────────────────│                  │         │
│         │                       │                      │                  │         │
│         │ 5. Polling estado     │                      │                  │         │
│         │    GET /cobros/{ref}  │                      │                  │         │
│         │──────────────────────▶│                      │                  │         │
│         │                       │                      │                  │         │
│         │ 6. Estado actualizado │                      │                  │         │
│         │◀──────────────────────│                      │                  │         │
│         │                       │                      │                  │         │
└─────────┴───────────────────────┴──────────────────────┴──────────────────┴────────┘
```

---

## 2. Componentes Existentes vs Requeridos

### Backend — Capa de Modelos (✅ COMPLETO)
```
app/models/payment.py
├── Transaction          ✅ Tabla principal, todos los campos
├── WebhookEvent         ✅ Auditoría completa
├── Reconciliation       ✅ Conciliación interna/proveedor
└── Enums                ✅ TransactionOrigin, Status, Provider, etc.
```

### Backend — Capa de Endpoints (✅ MONTADOS)
```
app/api/v1/endpoints/payments.py
├── POST   /cobros                 ✅ Crear cobro (usa Mock)
├── GET    /cobros/{reference}     ✅ Consultar + sync opcional
├── GET    /                       ✅ Listar con filtros
├── GET    /webhooks               ✅ Listar eventos
├── GET    /reconciliations        ✅ Listar conciliaciones
└── (Falta) PATCH /cobros/{ref}    ❌ Cancelar/actualizar manual

app/api/v1/endpoints/webhooks.py
├── POST   /pey                    ✅ HMAC + timestamp + idempotencia
├── POST   /affiliate/{network}    ✅ Genérico
├── POST   /test                   ✅ Desarrollo
└── process_pey_event()            ✅ Actualiza Transaction.status
```

### Backend — Servicios (⚠️ PARCIAL)
```
app/api/v1/endpoints/payments.py (inline)
├── MockPeyService                 ✅ Funcional para dev
│   ├── create_payment()           ✅ Retorna QR mock
│   ├── get_payment_status()       ⚠️ Random (no determinista)
│   └── verify_webhook_signature() ✅ HMAC-SHA256
│
├── get_pey_service()              ✅ Factory (retorna Mock)
│
└── ❌ FALTA: PeyAdapter real
    ├── HTTP Client autenticado
    ├── create_payment() real
    ├── get_payment_status() real
    ├── verify_webhook_signature() real
    └── Manejo errores, retry, timeouts
```

### Backend — Configuración (✅ LISTA)
```
app/core/config.py
├── PEY_API_KEY: None              ⚠️ Requiere credencial
├── PEY_API_SECRET: None           ⚠️ Requiere credencial
├── PEY_MERCHANT_ID: None          ⚠️ Requiere credencial
├── PEY_SANDBOX: true              ✅
├── PEY_BASE_URL: sandbox.pey.mx   ✅
└── PEY_WEBHOOK_SECRET: None       ⚠️ Crítico para HMAC
```

### Frontend — Types & API Client (⚠️ PARCIAL)
```
src/types/index.ts
├── Transaction, WebhookEvent      ✅ Completos
├── PaymentProvider, TransactionStatus, TransactionOrigin  ✅
├── PaymentConnection              ✅
└── (Falta) createCobro request/response types

src/services/apiClient.ts
├── payments.getTransactions()     ✅
├── payments.getTransaction()      ✅
├── payments.getWebhooks()         ✅
├── payments.reconcile()           ✅
├── payments.getConnections()      ✅
├── payments.testConnection()      ✅
└── ❌ FALTA: createCobro(), getCobroStatus()
```

### Frontend — Páginas (❌ AUSENTES)
```
src/pages/ (routing existe en App.tsx)
├── Payments.tsx                   ❌ NO EXISTE
├── Transactions.tsx               ❌ NO EXISTE
├── Webhooks.tsx                   ❌ NO EXISTE
└── Reconciliation.tsx             ❌ NO EXISTE
```

### Tests (⚠️ PARCIAL)
```
backend/tests/
├── test_webhooks.py               ✅ 2 tests passing
└── test_payments.py               ❌ NO EXISTE
```

---

## 3. Flujo de Datos Detallado

### 3.1 Crear Cobro (Happy Path Actual con Mock)

```
Usuario (Frontend)
    │
    ▼
POST /api/v1/payments/cobros
{
  amount: 100,
  currency: "MXN",
  origin: "direct_sale",
  provider: "pey",
  payment_method: "codi_qr",
  customer_email: "cliente@test.com"
}
    │
    ▼
Backend: create_cobro()
    │
    ├── Validar auth + workspace
    ├── Generar reference: "NEX-ABC123"
    ├── Verificar idempotency_key
    ├── Crear Transaction (PENDING)
    ├── Llamar MockPeyService.create_payment()
    │   └── Retorna: external_id, qr_code_url, qr_code_data (codi://), payment_url, expires_at
    ├── Actualizar Transaction con datos Pey
    └── Commit + Response
    │
    ▼
Response 201:
{
  reference: "NEX-ABC123",
  external_id: "pey_abc123",
  qr_code_url: "https://api.sandbox.pey.mx/qr/NEX-ABC123",
  qr_code_data: "codi://pay?amount=100&currency=MXN&reference=NEX-ABC123",
  payment_url: "https://sandbox.pey.mx/pay/NEX-ABC123",
  expires_at: "2026-12-15T11:00:00Z",
  status: "pending"
}
```

**BUG ACTUAL:** `datetime` no importado → `NameError` en línea 293

### 3.2 Webhook Pey (Happy Path)

```
Pey/CoDi (Sandbox)
    │
    ▼
POST /api/v1/webhooks/pey
Headers:
  X-Pey-Signature: sha256=...
  X-Pey-Timestamp: 2026-12-15T10:30:00Z
Body:
{
  "event_id": "evt_123",
  "event_type": "payment.confirmed",
  "timestamp": "2026-12-15T10:30:00Z",
  "data": {
    "reference": "NEX-ABC123",
    "amount": 100,
    "status": "confirmed",
    "transaction_id": "pey_txn_456"
  }
}
    │
    ▼
Backend: pey_webhook()
    │
    ├── Leer body raw (para HMAC)
    ├── Parse JSON
    ├── Validar event_id + event_type obligatorios
    ├── Verificar idempotencia (event_id único)
    ├── Crear WebhookEvent (RECEIVED)
    ├── Validar HMAC-SHA256 (si PEY_WEBHOOK_SECRET)
    ├── Validar timestamp (±5 min)
    ├── Buscar Transaction por reference
    ├── process_pey_event()
    │   └── Actualizar Transaction.status = CONFIRMED
    │       confirmed_at = now()
    │       external_id = transaction_id
    │       provider_response = data
    └── WebhookEvent = PROCESSED
    │
    ▼
Response 200: {"status": "processed", "event_id": "evt_123"}
```

### 3.3 Polling Estado (Frontend → Backend)

```
Frontend (cada 5-10 seg)
    │
    ▼
GET /api/v1/payments/cobros/NEX-ABC123
    │
    ▼
Backend: get_cobro_status()
    │
    ├── Buscar Transaction por reference + workspace
    ├── Si PENDING/PROCESSING y external_id existe:
    │   └── Llamar pey_service.get_payment_status(external_id)
    │       └── Si status cambió: actualizar Transaction + commit
    └── Retornar TransactionResponse completo
    │
    ▼
Response 200: Transaction con status actualizado
```

---

## 4. Puntos de Conexión (Integration Points)

| # | Componente Origen | Componente Destino | Contrato | Estado |
|---|-------------------|-------------------|----------|--------|
| 1 | Frontend Checkout | `POST /payments/cobros` | `PaymentRequestCreate` → `PaymentRequestResponse` | ✅ Definido |
| 2 | Frontend QR Display | `GET /payments/cobros/{ref}` | `TransactionResponse` con `qr_code_data`, `qr_code_url` | ✅ Definido |
| 3 | Frontend Polling | `GET /payments/cobros/{ref}` | `TransactionResponse` con `status` actualizado | ✅ Definido |
| 4 | Pey → Backend | `POST /webhooks/pey` | `PeyWebhookPayload` + HMAC headers | ✅ Implementado |
| 5 | Backend → Pey (Mock) | `MockPeyService.create_payment()` | Dict con `external_id`, `qr_code_*`, `payment_url`, `expires_at` | ✅ Mock |
| 6 | Backend → Pey (Real) | `PeyAdapter.create_payment()` | **PENDIENTE - Requiere docs oficiales** | ❌ Faltante |
| 7 | Backend → Pey (Status) | `PeyAdapter.get_payment_status()` | **PENDIENTE** | ❌ Faltante |
| 8 | Backend → Frontend (Real-time) | WebSocket / SSE para notificaciones push | **PENDIENTE** | ❌ Faltante |

---

## 5. Separación de Circuitos (Regla de Oro)

```
┌─────────────────────────────────────────────────────────────────┐
│                    TRANSACCIONES (Tabla Unificada)              │
├────────────────────────────┬────────────────────────────────────┤
│     CIRCUITO AFILIADOS     │      CIRCUITO COMERCIO DIRECTO     │
├────────────────────────────┼────────────────────────────────────┤
│ origin = AFFILIATE         │ origin = DIRECT_SALE               │
│ provider = MANUAL          │ provider = PEY | CODI              │
│ Comisión via Conversion    │ Pago via Transaction               │
│ Tracking: subid, click_id  │ QR CoDi, payment_url               │
│ Métricas: conversions,     │ Métricas: transactions,            │
│   commissions_verified     │   reconciliations, confirmed_at    │
│                            │                                     │
│ NUNCA MEZCLAR EN REPORTES  │ NUNCA MEZCLAR EN REPORTES          │
└────────────────────────────┴────────────────────────────────────┘
```

**En código:**
- `Transaction.origin` discrimina
- `Offer.commissions_verified` = solo afiliados confirmados
- `Transaction.status = CONFIRMED` + `provider = PEY` = pago directo confirmado
- Analytics: `is_simulated` flag separa mock vs real

---

## 6. Gaps Críticos para Producción

| Gap | Componente | Descripción | Esfuerzo |
|-----|------------|-------------|----------|
| **G1** | `PeyAdapter` real | Cliente HTTP autenticado a API Pey | 60 min |
| **G2** | Credenciales sandbox | `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_WEBHOOK_SECRET` | Bloqueante externo |
| **G3** | Documentación Pey | Endpoints, params, códigos error, formatos QR | Bloqueante externo |
| **G4** | Bug `datetime` | Import faltante en `payments.py:293` | 5 min |
| **G5** | Frontend Pages | 4 páginas: Payments, Transactions, Webhooks, Reconciliation | 60 min |
| **G6** | apiClient methods | `createCobro()`, `getCobroStatus()` | 15 min |
| **G7** | Test integración | `test_payments.py` con mock + sandbox real | 45 min |
| **G8** | CoDi (Banxico) | Verificar si mismo endpoint o API distinta | Investigación |
| **G9** | Conciliación job | Job periódico matching transactions ↔ provider | 30 min |
| **G10** | Notificaciones push | WebSocket/SSE para estado real-time | 30 min |

---

## 7. Mapa de Archivos a Modificar/Crear (NEXUS-PAY-002)

### Modificar (Existentes)
| Archivo | Cambios |
|---------|---------|
| `backend/app/api/v1/endpoints/payments.py` | Fix import `datetime` (línea 1), reemplazar `MockPeyService` con `PeyAdapter` |
| `backend/app/core/config.py` | Validar credenciales presentes en producción |
| `src/services/apiClient.ts` | Agregar `createCobro()`, `getCobroStatus()` |
| `src/types/index.ts` | Agregar types request/response createCobro |

### Crear (Nuevos)
| Archivo | Propósito |
|---------|-----------|
| `backend/app/integrations/pey_adapter.py` | **Adapter real Pey/CoDi** (cliente HTTP, auth, error handling) |
| `backend/app/integrations/__init__.py` | Exportar adapter |
| `backend/tests/test_payments.py` | Tests unitarios + integración |
| `src/pages/Payments.tsx` | Página crear cobro, mostrar QR |
| `src/pages/Transactions.tsx` | Listado + detalle + polling |
| `src/pages/Webhooks.tsx` | Visor eventos webhook |
| `src/pages/Reconciliation.tsx` | Conciliación manual |
| `src/components/ui/QRCodeDisplay.tsx` | Componente reutilizable QR CoDi |

---

## 8. Flujo de Implementación NEXUS-PAY-002

```
INICIO
  │
  ▼
┌─────────────────────────────────────┐
│ 1. Obtener credenciales Pey sandbox │◀── BLOQUEANTE EXTERNO
│    + Documentación oficial          │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 2. Fix bug datetime (5 min)         │
│    payments.py: add import datetime │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 3. Implementar PeyAdapter (60 min)  │
│    - HTTP client con auth           │
│    - create_payment() real          │
│    - get_payment_status() real      │
│    - verify_webhook_signature()     │
│    - Error handling, retry, timeout │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 4. Reemplazar MockPeyService        │
│    get_pey_service() → PeyAdapter   │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 5. Tests unitarios adapter (20 min) │
│    test_payments.py                 │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 6. Test integración sandbox (30 min)│
│    - Crear cobro real               │
│    - Verificar QR CoDi              │
│    - Simular webhook confirmado     │
│    - Verificar estado CONFIRMED     │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 7. Frontend: Páginas + apiClient    │
│    - Payments.tsx (crear + QR)      │
│    - Transactions.tsx (listar+poll) │
│    - apiClient methods              │
└─────────────────────────────────────┘
  │
  ▼
┌─────────────────────────────────────┐
│ 8. Test E2E completo (15 min)       │
│    Frontend → Backend → Pey → Webhook│
└─────────────────────────────────────┘
  │
  ▼
FIN: Listo para producción (pendiente credenciales prod)
```

---

## 9. Validación de Contrato Pey (Checklist)

Antes de implementar `PeyAdapter`, confirmar con documentación oficial:

- [ ] **Autenticación**: ¿API Key + Secret en header? ¿Bearer token? ¿OAuth2?
- [ ] **Endpoint Crear Cobro**: ¿POST `/cobros`? ¿Parámetros obligatorios?
- [ ] **Response Crear Cobro**: ¿Campos exactos? ¿`qr_code_data` en formato `codi://`?
- [ ] **Endpoint Consultar Estado**: ¿GET `/cobros/{id}`? ¿POST `/cobros/consultar`?
- [ ] **Webhook Events**: ¿Exactamente `payment.confirmed`, `payment.failed`, etc.?
- [ ] **Webhook Payload**: ¿Estructura exacta `data.reference`, `data.transaction_id`?
- [ ] **Firma HMAC**: ¿Header `X-Pey-Signature`? ¿Algoritmo SHA256? ¿Body raw o JSON string?
- [ ] **Timestamp**: ¿Header `X-Pey-Timestamp`? ¿Formato ISO8601? ¿Ventana tolerancia?
- [ ] **Idempotencia**: ¿Header `X-Pey-Event-ID`? ¿O en payload `event_id`?
- [ ] **Códigos Error**: ¿Lista completa? ¿Formato respuesta error?
- [ ] **CoDi (Banxico)**: ¿Mismo endpoint Pey? ¿Parámetros adicionales? ¿Formato QR estándar CoDi?
- [ ] **Límites**: ¿Monto min/max? ¿Expiración min/max? ¿Rate limits?
- [ ] **Monedas**: ¿Solo MXN? ¿Soporta USD?
- [ ] **Reembolsos**: ¿API cancelar/refund? ¿Webhook `payment.refunded`?

---

**Mapa completado. Listo para ejecutar NEXUS-PAY-002 tras resolver credenciales.**