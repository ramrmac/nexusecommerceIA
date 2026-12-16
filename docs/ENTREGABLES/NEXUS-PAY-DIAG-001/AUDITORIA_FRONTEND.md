# AUDITORIA FRONTEND — Pagos — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Área:** Frontend (React 19 + TypeScript + Vite)  
**Modo:** Solo lectura  
**Puerto:** 5173 (Vite dev server)

---

## 1. Página real de pagos y checkout

**No existe.** No hay archivo `src/pages/Payments.tsx` ni `src/pages/Checkout.tsx`.

Las únicas páginas implementadas en `src/pages/` son:
- `Dashboard.tsx`
- `Login.tsx`
- `MarketIntelligence.tsx`
- `Products.tsx`

Todas las demás rutas (incluidas todas las de `/payments*`) renderizan `PlaceholderPage` definido en `src/App.tsx`, que muestra un mensaje genérico "En desarrollo" sin ningún formulario, botón o campo de pago.

### Rutas `/payments*` registradas en `src/App.tsx`

| Ruta | Componente renderizado | Estado |
|------|----------------------|--------|
| `/payments` | `Pages.Payments` → `PlaceholderPage` | ❌ Placeholder |
| `/payments/transactions` | `Pages.Transactions` → `PlaceholderPage` | ❌ Placeholder |
| `/payments/webhooks` | `Pages.Webhooks` → `PlaceholderPage` | ❌ Placeholder |
| `/payments/reconciliation` | `Pages.Reconciliation` → `PlaceholderPage` | ❌ Placeholder |

**Conclusión:** El usuario **no puede crear una solicitud de cobro desde la interfaz**. No hay formulario de monto, teléfono, email ni método de pago.

---

## 2. Componentes y formularios existentes

No hay componentes específicos de pagos en `src/components/ui/`. Los componentes disponibles son genéricos:
- `Button.tsx`, `ConfirmModal.tsx`, `DataTable.tsx`, `DetailDrawer.tsx`, `Icon.tsx`, `InsightCard.tsx`, `KpiCard.tsx`, `States.tsx`, `StatusBadge.tsx`

No hay formulario de cobro, no hay campo de monto, no hay selector de método (CoDi Push / Payment Link), no hay display de QR ni de payment link.

---

## 3. Servicios Axios utilizados

Archivo: `src/services/apiClient.ts`

### Objeto `payments` del cliente API (línea 210)

```typescript
payments: {
  getTransactions:  (params) => apiClient.get('/payments/transactions', { params }),
  getTransaction:   (id) => apiClient.get(`/payments/transactions/${id}`),
  getWebhooks:      (params) => apiClient.get('/payments/webhooks', { params }),
  reconcile:        (transactionId, internalRecordId, matchType) =>
                      apiClient.post('/payments/reconcile', { transactionId, internalRecordId, matchType }),
  getConnections:   () => apiClient.get('/payments/connections'),
  testConnection:   (id) => apiClient.post(`/payments/connections/${id}/test`, {}),
},
```

### Métodos FALTANTES

No existe:
- `payments.createPayment` o `payments.createCobro`
- Ningún `apiClient.post('/payments/cobros', ...)` 

El endpoint `POST /payments/cobros` existe en el backend pero **no es invocable desde el frontend**.

### Endpoints llamados que el backend NO expone

| Llamada frontend | Endpoint | Backend lo expone? |
|-----------------|----------|-------------------|
| `getConnections()` | `GET /payments/connections` | ❌ No |
| `testConnection(id)` | `POST /payments/connections/{id}/test` | ❌ No |
| `reconcile(...)` | `POST /payments/reconcile` | ❌ No |

---

## 4. Métodos HTTP y endpoints invocados

| Método | Endpoint (frontend) | Backend equivalente | Estado |
|--------|--------------------|-------------------|--------|
| GET | `/payments/transactions` | `GET /payments/transactions` | ✅ Coincide |
| GET | `/payments/transactions/${id}` | `GET /payments/cobros/{reference}` | ⚠️ Ruta diferente (`id` vs `reference`, distinto path) |
| GET | `/payments/webhooks` | `GET /payments/webhooks` | ✅ Coincide |
| POST | `/payments/reconcile` | — | ❌ Backend no lo expone |
| GET | `/payments/connections` | — | ❌ Backend no lo expone |
| POST | `/payments/connections/{id}/test` | — | ❌ Backend no lo expone |
| POST | `/payments/cobros` | `POST /payments/cobros` | ❌ Frontend no lo llama |

---

## 5. Validaciones de formularios

**No hay formularios de pago.** No hay validaciones de monto, teléfono, email, método de pago, ni expiración.

---

## 6. Manejo de errores y respuestas

El `ApiClient` tiene un response interceptor que:
- Limpia el token y redirige a `/login` en 401
- Normaliza errores de respuesta

Pero como no hay llamadas de pago desde el frontend, este manejo nunca se ejecuta para flujos de cobro.

---

## 7. Autenticación y envío del token JWT

- El token se guarda en `localStorage` bajo la clave `nexus_auth_token`
- El interceptor de request añade `Authorization: Bearer <token>` a cada llamada
- `hasToken()` controla el acceso: sin token solo se permite `/login`

El backend valida el token mediante `get_current_user` (dependencia de FastAPI) en cada endpoint de pagos. Sin token válido, `POST /payments/cobros` retorna 401.

---

## 8. Diferencias entre rutas existentes y páginas realmente implementadas

| Ruta | ¿Está en el menú/navegación? | ¿Tiene página real? |
|------|------------------------------|---------------------|
| `/payments` | Sí (en MainLayout sidebar) | ❌ PlaceholderPage |
| `/payments/transactions` | Sí | ❌ PlaceholderPage |
| `/payments/webhooks` | Sí | ❌ PlaceholderPage |
| `/payments/reconciliation` | Sí | ❌ PlaceholderPage |

---

## 9. ¿Puede el usuario crear una solicitud de cobro desde la interfaz?

**NO.** No hay página, no hay formulario, no hay método API para crear cobros, no hay envío de datos de pago al backend.

---

## 10. Archivos del frontend relevantes

| Archivo | Relevancia |
|---------|------------|
| `src/App.tsx` | Define rutas `/payments*` como `PlaceholderPage` |
| `src/services/apiClient.ts` | Cliente Axios; objeto `payments` sin `createPayment`; llama a endpoints inexistentes |
| `src/types/index.ts` | Tipos `Transaction`, `PaymentConnection`, `ReconciliationRecord`, `WebhookEvent` |
| `src/services/mockData.ts` | Datos mock de transacciones (solo lectura, no se usa para crear pagos) |
| `src/pages/` | Falta `Payments.tsx` y `Checkout.tsx` |

---

## Tipos frontend vs backend (incompatibilidades)

| Campo | Frontend (`src/types/index.ts`) | Backend (`backend/app/models/payment.py`) |
|-------|----------------------------------|-------------------------------------------|
| `status` | `'pending' \| 'processing' \| 'completed' \| ...` | `PENDING \| PROCESSING \| CONFIRMED \| FAILED \| ...` |
| `amount` | `Money` = `{ amount: number; currency: string }` | `float` (1250.0) |
| `id` | `string` | `UUID` |
| `reference` | `string` | `String(100)` |
| `externalId` / `external_id` | `string?` | `String(255)?` |

El frontend espera `status: 'completed'` pero el backend usa `TransactionStatus.CONFIRMED = 'confirmed'`. Esto causaría fallos de tipado al mostrar transacciones.
