# MAPEO API FRONTEND ↔ BACKEND — NEXUS-PAY-004

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-004  
**Fecha:** 2026-12-16  

---

## 1. Endpoints de pagos — contrato backend verificado

Todos los endpoints requieren autenticación JWT (`Authorization: Bearer <token>`) y filtran por `workspace_id` del usuario autenticado.

| Método | Endpoint | Descripción | Código de éxito | Cuerpo de respuesta |
|--------|----------|-------------|-----------------|---------------------|
| POST | `/api/v1/payments/cobros` | Crear solicitud de cobro | 201 Created | `PaymentRequestResponse` |
| GET | `/api/v1/payments/cobros/{reference}` | Consultar cobro por referencia | 200 OK | `TransactionResponse` |
| GET | `/api/v1/payments/transactions` | Listar transacciones (paginado) | 200 OK | `PaginatedTransactions` |
| GET | `/api/v1/payments/webhooks` | Listar eventos de webhook | 200 OK | `List[WebhookEventResponse]` |
| GET | `/api/v1/payments/reconciliations` | Listar conciliaciones | 200 OK | `List[ReconciliationResponse]` |

### Esquemas backend (Pydantic)

#### PaymentRequestCreate (request de POST /cobros)
```python
amount: float                      # Requerido, > 0
currency: str = "MXN"
origin: TransactionOrigin = "direct_sale"
provider: PaymentProvider = "pey"
payment_method: str | None = "codi_qr"
customer_email: EmailStr | None = None
customer_phone: str | None = None
customer_name: str | None = None
merchant_account: str | None = None
merchant_name: str | None = None
affiliate_network: str | None = None
affiliate_product_id: str | None = None
tracking_id: str | None = None
subid: str | None = None
expires_in_minutes: int = 30
idempotency_key: str | None = None
```

#### PaymentRequestResponse / TransactionResponse (respuesta)
```python
id: str
reference: str
external_id: str | None
amount: float
currency: str
status: str  # pending, processing, confirmed, failed, expired, ...
payment_method: str | None
qr_code_url: str | None
qr_code_data: str | None
payment_url: str | None
expires_at: str | None
created_at: str
updated_at: str
is_simulated: bool = False   # NUEVO en NEXUS-PAY-004
```

#### PaginatedTransactions
```python
items: List[TransactionResponse]
total: int
page: int
page_size: int
total_pages: int
```

---

## 2. Endpoints eliminados del frontend (devolvían 404)

Los siguientes métodos se eliminaron de `apiClient.payments` porque el backend no los expone (verificado con HTTP 404 en pruebas en vivo):

| Método eliminado | Endpoint que llamaba | Motivo |
|-----------------|---------------------|--------|
| `reconcile` | `POST /payments/reconcile` | Endpoint inexistente en backend |
| `getConnections` | `GET /payments/connections` | Endpoint inexistente en backend |
| `testConnection` | `POST /payments/connections/{id}/test` | Endpoint inexistente en backend |
| `getTransaction` (antiguo) | `GET /payments/transactions/{id}` | Backend usa `/payments/cobros/{reference}` |

---

## 3. Métodos del cliente API frontend (`src/services/apiClient.ts`)

| Método | Endpoint | Tipo de retorno | Notas |
|--------|----------|-----------------|-------|
| `payments.createCobro(data)` | `POST /payments/cobros` | `CobroResponse` | Nuevo en NEXUS-PAY-004 |
| `payments.getCobro(reference)` | `GET /payments/cobros/{reference}` | `CobroResponse` | Nuevo (reemplaza `getTransaction`) |
| `payments.getTransactions(params)` | `GET /payments/transactions` | `CobroListResponse` | Antes `getTransactions` con tipo `Transaction` |
| `payments.getWebhooks(params)` | `GET /payments/webhooks` | `WebhookEvent[]` | Sin cambios |
| `payments.getReconciliations(params)` | `GET /payments/reconciliations` | `ReconciliationRecord[]` | Nuevo |

---

## 4. Tipos TypeScript alineados con backend (`src/types/index.ts`)

### CobroResponse (nuevo)
```typescript
interface CobroResponse {
  id: string;
  reference: string;
  external_id?: string;
  amount: number;              // float del backend, no Money
  currency: string;
  status: TransactionStatus;   // 'confirmed' no 'completed'
  payment_method?: string;
  qr_code_url?: string;
  qr_code_data?: string;
  payment_url?: string;
  expires_at?: string;
  created_at: string;
  updated_at: string;
  isSimulated?: boolean;       // is_simulated del backend
}
```

### CobroListResponse (nuevo)
```typescript
interface CobroListResponse {
  items: CobroResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
```

### Transaction (modificado)
- `status`: `'completed'` → `'confirmed'` (alineado con backend)
- `isSimulated: boolean` añadido (backend: `is_simulated`)

### TransactionStatus (modificado)
- `'completed'` eliminado, `'confirmed'` añadido (coincide con `TransactionStatus.CONFIRMED` del backend)

---

## 5. Flujo de datos completo

```
Usuario abre /payments
  → Frontend carga GET /payments/transactions (con JWT)
  → Backend filtra por workspace_id del usuario
  → Retorna lista de CobroResponse

Usuario llena formulario y hace clic en "Crear solicitud de cobro"
  → Frontend llama POST /payments/cobros (con JWT)
  → Backend valida workspace, crea Transaction con is_simulated=True
  → Backend llama MockPeyService.create_payment() (datos simulados)
  → Retorna CobroResponse con referencia, QR, payment_url

Frontend muestra pantalla de confirmación
  → Muestra referencia, importe, método, estado, expiración
  → Indica "[Simulado]" si is_simulated es true
  → No afirma que el pago fue recibido

Usuario consulta estado de un cobro
  → Frontend llama GET /payments/cobros/{reference}
  → Backend retorna TransactionResponse sin cambiar estado aleatoriamente
```

---

## 6. Aislamiento por organización

Todos los endpoints filtran por `workspace_id`:
```python
workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
query = select(Model).where(Model.workspace_id == workspace_id)
```
Un usuario autenticado solo puede ver y crear cobros en su propio workspace. No puede acceder a cobros de otro workspace modificando la referencia en la URL.

---

## 7. Indicador de simulación

- Backend: `is_simulated = True` se persiste en `Transaction` al crear vía `MockPeyService`
- Backend: `is_simulated` se devuelve en `PaymentRequestResponse` y `TransactionResponse`
- Frontend: `CobroResponse.isSimulated` (opcional, default `true` si no viene del backend)
- Frontend: Badge "[Simulado]" en el listado y pantalla de confirmación
- Frontend: Estadísticas separan "Simulados" del resto
- Frontend: Mensaje explícito "⚠️ Operación en modo simulado (sandbox). No se realizan cobros reales."

---

## 8. Endpoints NO implementados (pendiente fase futura)

El backend no expone y el frontend no llama:
- `POST /payments/reconcile` — Conciliación manual
- `GET /payments/connections` — Conexiones de proveedores de pago
- `POST /payments/connections/{id}/test` — Probar conexión

Si se necesitan en el futuro, deben crearse como endpoints reales del backend, no simulados.
