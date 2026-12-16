# MAPA DE FLUJO DE PAGOS — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Modo:** Solo lectura  
**Estado:** Documentación del flujo actual (roto en varios puntos)

---

## Flujo ideal (deseado para el demo)

```
Usuario → Página /payments (checkout) → Formulario: monto, teléfono/email, método
      → frontend llama POST /payments/cobros (con JWT)
      → backend valida usuario/workspace
      → backend crea Transaction (status=PENDING) en SQLite
      → backend llama Pey API (CoDi Push o Payment Link)
      → backend guarda external_id, qr_code_url, payment_url, expires_at
      → frontend muestra QR / link de pago al usuario
      → Usuario paga por CoDi o link
      → Pey envía webhook → backend valida firma → actualiza Transaction a CONFIRMED
      → frontend consulta GET /payments/cobros/{reference} → muestra estado
```

---

## Flujo actual (roto)

### Paso 1 — Acceso al usuario
```
Usuario navega a /payments* → PlaceholderPage ("En desarrollo")
                              └─ No hay formulario, no hay botón de cobro
                              └─ IMPOSIBLE crear solicitud de pago desde UI
```

### Paso 2 — Creación de cobro (backend existe, frontend no lo usa)
```
[No hay invocación desde frontend]
Backend: POST /payments/cobros
  └─ Valida JWT (get_current_user)
  └─ Valida workspace_id
  └─ Crea Transaction en SQLite (status=PENDING)
  └─ Llama get_pey_service() → MockPeyService.create_payment()
       └─ Devuelve external_id, qr_code_url, qr_code_data, payment_url (ficticios, sin llamar a Pey real)
  └─ Guarda en BD y retorna PaymentRequestResponse
```

### Paso 3 — Consulta de estado (backend existe, frontend puede llamarlo pero no lo usa en una página de pago)
```
GET /payments/cobros/{reference}
  └─ Si status PENDING/PROCESSING, consulta MockPeyService.get_payment_status()
       └─ Devuelve estado aleatorio: pending | confirmed | failed | expired
  └─ Actualiza Transaction si cambió
  └─ Retorna TransactionResponse
```

### Paso 4 — Listado de transacciones (backend existe)
```
GET /payments/transactions
  └─ Listado paginado filtrado por workspace
```

### Paso 5 — Webhooks (backend existe, sin eventos reales)
```
GET /payments/webhooks
  └─ Siempre vacío (0 registros en webhook_events)
  └─ No hay endpoint POST para recibir webhooks de Pey
```

### Paso 6 — Conciliación (frontend llama endpoints que no existen)
```
Frontend llama: POST /payments/reconcile   → BACKEND NO LO EXPONE (404)
Frontend llama: GET /payments/connections   → BACKEND NO LO EXPONE (404)
Frontend llama: POST /payments/connections/{id}/test → BACKEND NO LO EXPONE (404)
```

---

## Matriz de endpoints: frontend vs backend

| Acción | Frontend (apiClient.ts) | Backend (payments.py) | Estado |
|--------|------------------------|----------------------|--------|
| Crear cobro | ❌ No existe `createPayment`/`createCobro` | ✅ `POST /payments/cobros` | **Roto — no conectado** |
| Consultar cobro por referencia | ✅ `getTransaction(id)` → `/payments/transactions/{id}` | ✅ `GET /payments/cobros/{reference}` | **Incompatible (ruta diferente)** |
| Listar transacciones | ✅ `getTransactions()` → `/payments/transactions` | ✅ `GET /payments/transactions` | ✅ OK |
| Consultar webhooks | ✅ `getWebhooks()` → `/payments/webhooks` | ✅ `GET /payments/webhooks` | ✅ OK |
| Conciliar | ✅ `reconcile()` → `POST /payments/reconcile` | ❌ No existe | **Roto — endpoint inexistente** |
| Conexiones de pago | ✅ `getConnections()` → `/payments/connections` | ❌ No existe | **Roto — endpoint inexistente** |
| Probar conexión | ✅ `testConnection(id)` → `POST /payments/connections/{id}/test` | ❌ No existe | **Roto — endpoint inexistente** |

---

## Componentes de pago existentes

| Archivo | Contenido | Estado |
|---------|-----------|--------|
| `src/pages/Payments.tsx` | ❌ No existe | **Faltante** |
| `src/pages/Checkout.tsx` | ❌ No existe | **Faltante** |
| `src/components/ui/` | Button, ConfirmModal, DataTable, DetailDrawer, Icon, InsightCard, KpiCard, States, StatusBadge | Ninguno específico de pagos |
| `src/App.tsx` | Rutas `/payments`, `/payments/transactions`, `/payments/webhooks`, `/payments/reconciliation` → `PlaceholderPage` | **Placeholder** |

---

## Integración Pey (clasificación)

| Funcionalidad | Implementación | Clasificación |
|---------------|----------------|---------------|
| CoDi Push (`POST /codi/pn`) | `PeyAdapter.create_codi_push()` en `pey_adapter.py` | **IMPLEMENTADA SIN VERIFICAR** — clase existe, no usada por ningún endpoint, requiere `PEY_API_KEY` |
| Payment Links (`POST /payment-link/create`) | `PeyAdapter.create_payment_link()` en `pey_adapter.py` | **IMPLEMENTADA SIN VERIFICAR** — misma situación |
| Webhook verification (Standard Webhooks) | `PeyAdapter.verify_webhook_signature()` | **IMPLEMENTADA SIN VERIFICAR** |
| `get_pey_service()` usado por endpoints | Retorna `MockPeyService()` (clase simple en payments.py) | **MOCK** — estados aleatorios, sin llamar a Pey real |
| `MockPeyService` en pey_adapter.py | Clase separada con `create_codi_push` / `create_payment_link` mock | **MOCK** |
| `PEY_API_KEY` configurada | `.env` raíz tiene valor; backend config lee `None` desde `backend/` | **BLOQUEADA POR CONFIGURACIÓN** |

---

## Puntos de ruptura identificados

1. **Ruptura UI**: No hay página de pago. El usuario no puede iniciar un cobro.
2. **Ruptura API frontend→backend**: `POST /payments/cobros` existe en backend pero no es invocable desde frontend (falta método en `apiClient`).
3. **Ruptura de rutas**: Frontend llama `POST /payments/reconcile`, `GET /payments/connections`, `POST /payments/connections/{id}/test` que no existen en backend.
4. **Ruptura de ruta de cobro**: Backend expone `GET /payments/cobros/{reference}` pero frontend consulta `/payments/transactions/{id}` (ruta diferente).
5. **Ruptura Pey**: `PeyAdapter` real no conectado; `PEY_API_KEY` no cargada; se usa mock sin verificación externa.
6. **Ruptura de puerto**: `.env` dice 8001, Vite proxy apunta a 8000, backend corre en 8000.
