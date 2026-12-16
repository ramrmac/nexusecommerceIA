# ARQUITECTURA DE PAGOS — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  

---

## 1. Arquitectura general

```
┌─────────────────────────────────────────────────────────────────┐
│                    NEXUS AFFILIATE COMMERCE AI                   │
│  (Aplicación Full-Stack JavaScript/TypeScript + FastAPI)         │
└─────────────────────────────────────────────────────────────────┘
```

### Capas del sistema

```
┌─────────────────────────────────────────────────────────────────┐
│  CAPA 3: PRESENTACIÓN (Frontend)                                │
│  └─ React 19 + TypeScript + Vite                                │
│  └─ src/pages/Payments.tsx                                     │
│  └─ src/components/ui/ (Botones, StatusBadge, DataTable)       │
│  └─ src/hooks/ (useNavigate, useState, useEffect, useMemo)     │
│  └─ src/utils/formatters.ts                                    │
│  └─ TypeScript compilation                                     │
│  └─ npm run build                                              │
│                                                                 │
│  CAPA 2: LÓGICA Y SERVICIOS (Frontend + Backend)               │
│  ├─ src/services/apiClient.ts                                  │
│  │   └─ apiClient: axios instance con interceptores              │
│  │   └─ api.payments.createCobro()                              │
│  │   └─ api.payments.getCobro()                                │
│  │   └─ api.payments.getTransactions()                          │
│  │   └─ api.payments.getWebhooks()                              │
│  │   └─ api.payments.getReconciliations()                       │
│  └─ backend/app/api/v1/endpoints/payments.py                   │
│  │   └─ create_cobro()                                          │
│  │   └─ get_cobro_status()                                      │
│  │   └─ list_transactions()                                     │
│  │   └─ list_webhook_events()                                   │
│  │   └─ list_reconciliations()                                  │
│  └─ backend/app/integrations/pey_adapter.py                    │
│  │   └─ PeyAdapter (real): CoDi Push, Payment Links, Webhooks   │
│  │   └─ MockPeyService (mock): simulación sin API real         │
│  └─ backend/app/core/config.py                                │
│  │   └─ Settings: PEY_API_KEY, PEY_BASE_URL, etc.              │
│  └─ backend/app/services/                                      │
│                                                                 │
│  CAPA 1: BASE DE DATOS Y SEGURIDAD                              │
│  └─ SQLite (nexus.db)                                           │
│  └─ SQLAlchemy ORM (async)                                      │
│  └─ Modelos: Transaction, WebhookEvent, Reconciliation          │
│  └─ JWT Authentication (FastAPI Depends)                       │
│  └─ CORS: http://localhost:5173, http://127.0.0.1:5173         │
│  └─ is_simulated flag en todas las transacciones                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Flujo de datos: CoDi Push (simulado)

```
1. Usuario entra a /payments y ve el listado
2. Usuario hace clic en "Nuevo cobro"
3. Formulario: importe, moneda, método (codi_push), nombre cliente, email, teléfono, expiración
4. Usuario subete el formulario
5. Frontend: api.payments.createCobro({
       amount: number,
       currency: "MXN",
       payment_method: "codi_push",
       customer_email: "cliente@test.com",
       customer_phone: "5512345678" (opcional, obligatorio para codi_push),
       customer_name: "Nombre del cliente",
       expires_in_minutes: 30
   })
6. Backend receive → Valida JWT + workspace_id
7. Backend: Transaction(
       reference="NEX-XXXXXXX",
       amount=amount,
       currency="MXN",
       provider="pey",
       payment_method="codi_push",
       origin="direct_sale",
       status="pending",
       is_simulated=True,  ← SEMPRE TRUE en mock
       customer_email=..., customer_phone=..., customer_name=...
       workspace_id=user.workspaces[0].id
   )
8. Backend: MockPeyService.create_payment() →
   {
     "external_id": "pey_XXXXXXXX",
     "qr_code_url": "https://api.sandbox.pey.mx/qr/NEX-XXXXXXX",
     "qr_code_data": "codi://pay?amount=XXX&currency=MXN&reference=NEX-XXXXXXX",
     "payment_url": "https://sandbox.pey.mx/pay/NEX-XXXXXXX",
     "expires_at": "YYYY-MM-DDTHH:MM:SS+00:00"
   }
9. Backend actualiza Transaction con los datos del mock
10. Backend retorna PaymentRequestResponse con:
    - reference, amount, currency, status="pending"
    - qr_code_url, payment_url, expires_at
    - is_simulated=True
11. Frontend muestra pantalla de confirmación:
    - Referencia: NEX-XXXXXXX
    - Importe: $XXX MXN
    - Método: CoDi Push
    - Estado: Pendiente
    - "[Simulado]" badge
    - Enlace de pago: https://sandbox.pey.mx/pay/NEX-XXXXXXX
    - Tiempo de expiración

12. Frontend: api.payments.getCobro(reference) → GET /api/v1/payments/cobros/{reference}
13. Backend retorna TransactionResponse con:
    - mismo datos + is_simulado=True (estado estable, no cambia aleatoriamente)
14. Frontend actualiza vista, muestra "[Simulado]" badge

```

### Flujo de datos: Payment Links (simulado)

Flujo similar al CoDi Push, pero con:
- Datos obligatorios: amount, successUrl, backUrl, clientReferenceId
- Backend crea PaymentLinkRequest y llama a MockPeyService.create_payment_link()
- Retorna PaymentLinkResponse con id y url
- Frontend muestra enlace: https://sandbox.pey.mx/pay/{payment_link_id}
- El cliente abre el enlace y realiza el pago en el entorno de Pey
- El sistema espera webhook o consulta oficial para confirmar

---

## 3. Arquitectura Pey (Integración Real - Pendiente)

Cuando existan credenciales PEY_API_KEY configuradas:

```
┌─────────────────────────────────────────────────────────────────┐
│                      CAPA: PEY ADAPTER                          │
│  backend/app/integrations/pey_adapter.py                       │
│                                                                 │
│  Métodos implementados:                                         │
│  │  • create_codi_push(request: CodiPushRequest) → CodiPushResponse│
│  │  • create_payment_link(request: PaymentLinkRequest) →        │
│  │    PaymentLinkResponse                                       │
│  │  • get_codi_push_status(transaction_id: str) → dict           │
│  │  • get_payment_link(payment_link_id: str) → dict             │
│  │  • verify_webhook_signature(payload, headers) → (id, timestamp)│
│  │  • _handle_response(response, model_class)                   │
│  │  • _handle_raw_response(response) → dict                     │
│  │  • get_pey_adapter() → PeyAdapter (carece credenciales)       │
│  │  • get_mock_pey_adapter() → PeyAdapter (mock sin credenciales)│
│  │  • get_pey_service() → PeyAdapter | MockPeyService            │
│  │       ← depends on PEY_API_KEY configuration                 │
│  │                                                                 │
│  Contractos oficiales:                                          │
│  │  • POST /codi/pn          (CoDi Push)                         │
│  │  • POST /payment-link/create  (Payment Links)                │
│  │  • GET /codi/pn/{transaction_id} (status)                    │
│  │  • GET /payment-link/{id}      (details)                     │
│  │  • Standard Webhooks (firma HMAC-SHA256, headers v1, v2, v3) │
│  │                                                                 │
│  Configuración requerida:                                       │
│  │  • PEY_API_KEY                          (obligatorio)             │
│  │  • PEY_BASE_URL              (default: https://api.pey.mx)    │
│  │  • PEY_ENVIRONMENT           (sandbox | production)            │
│  │  • PEY_WEBHOOK_SECRET          (para webhook verification)     │
│  │                                                                 │
│  Flujo real:                                                    │
│  1. Usuario crea cobro → Backend valida + MockPeyService o PeyAdapter│
│  2. PeyAdapter.create_codi_push() → POST /codi/pn                │
│  3. Pey responde → Backend registra external_id, codiId, etc.     │
│  4. Backend actualiza Transaction con datos reales               │
│  5. (Opcional) Webhook recibido → Backend verifica firma + actualiza│
│  6. Frontend consulta estado → GET /payments/cobros/{reference}    │
│  7. Si webhook confirma → Transaction.status = confirmed          │
│  8. Frontend actualiza UI: quita "[Simulado]", muestra datos reales│
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Flujo de webhooks (Standard Webhooks de Pey)

```
1. Pey envía POST a /api/v1/webhooks/pey
2. Backend recibe evento con headers:
   - webhook-id, webhook-timestamp, webhook-signature
3. Backend valida:
   a. Firma HMAC-SHA256 con PEY_WEBHOOK_SECRET
   b. Timestamp dentro de tolerancia de 5 minutos
   c. Estructura del payload obligatoria
4. Backend verifica idempotencia:
   - ¿Ya existe este event_id en webhook_events?
   - Si existe → procesar idempotentemente, si no → nuevo evento
5. Backend determina el tipo de evento:
   - codi.pn.payment_received → pago confirmado
   - payment_link.status_updated → estado actualizado
6. Backend busca la transacción asociada:
   - Buscar por provider_transaction_id o referencia
7. Backend valida importe y moneda:
   - Comparar importe del webhook con importe de la transacción
8. Backend valida el estado:
   - Si status = "paid" o "confirmed" → actualizar transacción
   - Si status = "failed" → marcar transacción como fallida
9. Backend actualiza transacción:
   - transaction.status = confirmed/failed
   - transaction.confirmed_at = ahora o fecha del webhook
   - transaction.provider_response = {...}
10. Backend actualiza pedido si corresponde:
    - Cambiar estado del pedido de "pendiente" a "pagado"
    - Registrar importe pagado
11. Backend responde 200 OK a Pey
12. Pey considera el webhook procesado
```

---

## 5. Aislamiento por workspace

Todas las operaciones de pago filtran por `workspace_id`:

```python
workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
if not workspace_id:
    raise HTTPException(400, "User must belong to a workspace")

query = select(Model).where(Model.workspace_id == workspace_id)
```

Esto garantiza que un usuario solo puede:
- Crear cobros en su propio workspace
- Consultar sus propias transacciones
- Ver sus propios webhooks
- No puede acceder a datos de otros usuarios/workspaces

---

## 5. Estados de transacción (ciclo de vida)

```
pending  →  created, waiting for payment
           ↓
processing →  payment initiated (CoDi Push enviado / Payment Link creado)
           ↓
confirmed  ←←←  pago verificado (webhook oficial o consulta exitosa)
           ↓
failed     ←←←  pago fallido (fondos insuficientes, expiración, error del proveedor)
           ↓
expired    ←←←  solicitud expirada (timeout expires_in_minutes)
           ↓
refunded   ←←←  reembolsado (explicitamente)
           ↓
cancelled  ←←←  cancelado por usuario/merchant
```

**NOTA:** Un estado `pending` **no** significa "pagado". Solo significa "creado y esperando". Solo `confirmed` (con evidencia válida) significa que el pago se realizó.

---

## 5. Indicadores de simulación

| Indicador | Valor | Significado |
|-----------|-------|-------------|
| `is_simulated` (backend) | `True` | Transacción creada vía MockPeyService (modo desarrollo) |
| `is_simulated` (backend) | `False` | Transacción creada con Pey real o datos migrados |
| `"[Simulado]"` (frontend) | Mostrado | Badge visual en listado y confirmación |
| `status` = `pending` | Siempre | En mock, el status permanece "pending" (no cambia aleatoriamente) |
| `status` = `confirmed` | Con evidencia | Solo con webhook oficial o consulta verificada |

---

## 5. Dependencias externas pendientes

| Dependencia | Estado | Acción |
|-------------|--------|--------|
| `PEY_API_KEY` en `backend/.env` | No configurada | Configurar para integración real |
| `PEY_WEBHOOK_SECRET` | No configurado | Necesario para webhook verification |
| Dominio/HTTPS público | No configurado | Opcional para webhooks reales (usar túnel) |
| Documentación oficial Pey | Consultada | Tener como referencia |
| Playwright / navegador E2E | No ejecutado | Programar pruebas en navegador |
| Credenciales Pey real | No proporcionadas | Pendiente del usuario |

---

## 6. Comandos de verificación

```bash
# Verificar backend
cd /i/PROYECTOS/nexuscommerceIA/backend
python -m uvicorn "app.main:create_app" --factory --host 127.0.0.1 --port 8000

# Verificar frontend  
cd /i/PROYECTOS/nexuscommerceIA
npm run dev  # frontend en http://localhost:5173

# Probar API
curl -s http://127.0.0.1:8000/health
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login -d 'username=user@test.com&password=Test1234!'

# Probar creación de cobro
curl -s -X POST http://127.0.0.1:8000/api/v1/payments/cobros \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"amount":100,"currency":"MXN","payment_method":"codi_push","customer_email":"test@test.com","customer_name":"Test","expires_in_minutes":30}'

# Probar lista de transacciones
curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8000/api/v1/payments/transactions
```