# PLAN DE CORRECCION — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Clasificación diagnosticada:** `FRONTEND_NO_CONECTADO`  
**Prioridad:** CRÍTICA  
**Modo:** Plan de acción — no se han implementado cambios aún  

---

## Orden de ejecución (por prioridad)

---

## FASE 1 — Conectividad base (bloqueante, sin cambios de lógica)

### 1.1 Alinear puerto de API del frontend

**Archivo:** `.env` (raíz)

**Cambio:** `VITE_API_BASE_URL=http://localhost:8000/api/v1` (cambiar 8001 → 8000)

**Por qué:** El backend corre en 8000. El frontend llama directamente a `baseURL` sin pasar por el proxy de Vite. Con el puerto 8001 las peticiones fallan por conexión rechazada.

**Riesgo:** Ninguno. Es un cambio de configuración.

---

### 1.2 Crear `backend/.env` con credenciales Pey (o asegurar carga del `.env` raíz)

**Archivo:** `backend/.env` (nuevo) o ajustar `model_config` de `config.py`

**Contenido mínimo sugerido:**
```
PEY_API_KEY=sk_live_oq-iYyhrHAVzwHnkEzwPX8LaU2uru6I_
PEY_BASE_URL=https://api.sandbox.pey.mx
PEY_WEBHOOK_SECRET=
PEY_SANDBOX=True
PEY_ENVIRONMENT=development
```

**Por qué:** Al ejecutar desde `backend/`, `config.py` busca `.env` en ese directorio y no lo encuentra. `PEY_API_KEY` queda en `None`, bloqueando la instanciación de `PeyAdapter`.

**Riesgo:** El `.env` raíz contiene una `PEY_API_KEY` con entorno `production`. No commitear este archivo. Usar sandbox para desarrollo.

---

### 1.3 Crear endpoint faltante en backend: `POST /payments/reconcile`

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

**Por qué:** `apiClient.payments.reconcile()` llama a este endpoint y no existe. El frontend lo invocaría y recibiría 404.

**Esquema sugerido:**
```python
class ReconcileRequest(BaseModel):
    transactionId: str
    internalRecordId: str
    matchType: str

@router.post("/reconcile", response_model=ReconciliationResponse)
async def reconcile_transaction(...):
    # Crear registro de conciliación en BD
    ...
```

**Riesgo:** Bajo. Es un endpoint nuevo que no duplica funcionalidad existente.

---

### 1.4 Crear endpoints faltantes en backend: `GET /payments/connections` y `POST /payments/connections/{id}/test`

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

**Por qué:** `apiClient.payments.getConnections()` y `apiClient.payments.testConnection()` llaman a endpoints que no existen.

**Esquema sugerido:**
```python
@router.get("/connections", response_model=List[PaymentConnectionResponse])
async def list_payment_connections(...):
    ...

@router.post("/connections/{connection_id}/test")
async def test_payment_connection(connection_id: str, ...):
    ...
```

**Riesgo:** Bajo.

---

### 1.5 Alinear ruta de consulta de cobro por referencia

**Problema:** Backend expone `GET /payments/cobros/{reference}` pero frontend consulta `GET /payments/transactions/{id}`.

**Opción A (recomendada):** Mantener ambos en backend. El frontend puede seguir usando `/payments/transactions/{id}` para listado y `/payments/cobros/{reference}` para consulta por referencia comercial.

**Opción B:** Añadir alias en backend para que `/payments/transactions/{reference}` también funcione como consulta por reference.

**Riesgo:** Bajo.

---

## FASE 2 — Frontend: página de pagos y cliente API (bloqueante para el flujo de usuario)

### 2.1 Crear página de pagos (`src/pages/Payments.tsx`)

**Por qué:** No existe. Todas las rutas `/payments*` son `PlaceholderPage`. El usuario no puede iniciar ningún cobro.

**Contenido mínimo:**
- Formulario: monto (MXN), concepto, teléfono del pagador (para CoDi Push) o email (para Payment Link)
- Selector de método: `codi_push` o `payment_link`
- Botón "Crear cobro" que llama a `apiClient.payments.createPayment()`
- Display de resultado: QR code URL, payment link, estado

**Riesgo:** Medio. Es nuevo código; debe seguir los patrones de `Products.tsx` y `Dashboard.tsx`.

---

### 2.2 Añadir método `payments.createPayment` al cliente API

**Archivo:** `src/services/apiClient.ts`

**Cambio:** Añadir al objeto `payments`:
```typescript
createPayment: (data: {
  amount: number;
  currency?: string;
  paymentMethod?: string;
  customerEmail?: string;
  customerPhone?: string;
  customerName?: string;
  reference?: string;
}) => apiClient.post<import('../types').PaymentRequestResponse>('/payments/cobros', data),
```

**Por qué:** El backend tiene `POST /payments/cobros` pero el frontend no tiene método para llamarlo.

**Riesgo:** Bajo. Es una llamada HTTP estándar.

---

### 2.3 Corregir o eliminar llamadas a endpoints inexistentes

**Archivo:** `src/services/apiClient.ts`

**Acciones:**
- `payments.reconcile()` → llama a `POST /payments/reconcile` (inexistente). Una vez creado el endpoint en backend (FASE 1.3), esta llamada funcionará. Mientras tanto, comentar o marcar como pendiente.
- `payments.getConnections()` → llama a `GET /payments/connections` (inexistente). Idem tras FASE 1.4.
- `payments.testConnection()` → llama a `POST /payments/connections/{id}/test` (inexistente). Idem tras FASE 1.4.

**Riesgo:** Bajo.

---

### 2.4 Alinear tipos frontend-backend de Transaction

**Archivo:** `src/types/index.ts`

**Problemas:**
- `status`: frontend usa `'completed'`, backend usa `'confirmed'`
- `amount`: frontend usa `Money = {amount, currency}`, backend usa `float`

**Cambio:** Añadir `'confirmed'` al union type `TransactionStatus` y ajustar mapeo al mostrar datos.

**Riesgo:** Bajo. Cambio de tipos solo.

---

## FASE 3 — Integración Pey real (cuando haya credenciales válidas)

### 3.1 Conectar `PeyAdapter` a los endpoints de pago

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

**Cambio:** Reemplazar `get_pey_service()` para que retorne una instancia de `PeyAdapter` (de `pey_adapter.py`) en lugar de `MockPeyService`, cuando `PEY_API_KEY` esté configurada.

**Por qué:** Actualmente `create_cobro()` usa `MockPeyService` que devuelve datos ficticios sin llamar a Pey real.

**Riesgo:** Medio. Requiere credenciales reales de Pey y manejo de errores de red.

---

### 3.2 Añadir endpoint receptor de webhooks de Pey

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

**Por qué:** No hay endpoint `POST` para recibir webhooks de Pey. Solo existe `GET /payments/webhooks` para listar eventos almacenados.

**Esquema sugerido:**
```python
@router.post("/webhooks/pey")
async def pey_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    # Verificar firma con PeyAdapter.verify_webhook_signature
    # Almacenar WebhookEvent
    # Actualizar Transaction si es payment_received / status_updated
    ...
```

**Riesgo:** Medio. Requiere `PEY_WEBHOOK_SECRET` configurado.

---

### 3.3 Implementar sincronización de estado con Pey real

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

**Por qué:** `get_cobro_status()` actualmente consulta `MockPeyService.get_payment_status()` que devuelve estado aleatorio. Con Pey real, debería consultar la API de Pey para obtener el estado verdadero.

**Riesgo:** Medio. Requiere credenciales y entorno de prueba de Pey.

---

## FASE 4 — Correcciones adicionales (no bloqueantes para el demo)

### 4.1 Corregir errores de TypeScript en `charts/index.tsx`

**Archivo:** `src/components/charts/index.tsx`

**Problema:** 9 errores TS en los formateadores de tooltip de recharts v3 (`value: number | undefined` vs `number`).

**Cambio:** Ajustar `tooltipFormatter1` y `tooltipFormatter2` para aceptar `number | undefined` y hacer `as any` consistente, o añadir comprobación de `undefined` antes de usar `.toLocaleString()`.

**Riesgo:** Bajo. Bloquea `npm run build` pero no afecta directamente a pagos.

---

### 4.2 Crear página de checkout (`src/pages/Checkout.tsx`)

**Por qué:** Flujo completo de pago requiere una página de checkout después de crear el cobro.

**Riesgo:** Medio. Opcional para el MVP de pagos.

---

### 4.3 Añadir pruebas de frontend para pagos

**Archivo:** `src/pages/Payments.test.tsx` (nuevo)

**Por qué:** No hay tests de frontend. El backend tiene suite de pytest pero el frontend no tiene tests.

**Riesgo:** Bajo. Opcional.

---

## Estimación de esfuerzo

| Fase | Esfuerzo | Bloqueante para demo |
|------|----------|---------------------|
| FASE 1 (conectividad + endpoints faltantes) | ~2-4 horas | Sí |
| FASE 2 (página de pagos + cliente API) | ~4-8 horas | Sí |
| FASE 3 (Pey real) | Indefinido (requiere credenciales) | No (mock funciona para demo) |
| FASE 4 (correcciones adicionales) | ~2-4 horas | No |

---

## Criterios de éxito para el demo

1. El usuario puede navegar a `/payments` y ver un formulario de cobro
2. El usuario puede enviar monto, teléfono/email y método de pago
3. El backend recibe `POST /payments/cobros`, crea una transacción y retorna QR/payment link
4. El frontend muestra el resultado del cobro al usuario
5. Las llamadas a `/payments/reconcile`, `/payments/connections`, etc. no fallan con 404

---

## Archivos que requieren cambios (lista consolidada)

| Archivo | Cambio | Fase |
|---------|--------|------|
| `.env` | `VITE_API_BASE_URL` → 8000 | 1.1 |
| `backend/.env` | Crear con `PEY_API_KEY`, `PEY_BASE_URL`, etc. | 1.2 |
| `backend/app/api/v1/endpoints/payments.py` | Añadir `POST /payments/reconcile`, `GET /payments/connections`, `POST /payments/connections/{id}/test` | 1.3, 1.4 |
| `src/services/apiClient.ts` | Añadir `payments.createPayment`; corregir/eliminar llamadas a endpoints inexistentes | 2.2, 2.3 |
| `src/pages/Payments.tsx` | Crear página de pagos con formulario | 2.1 |
| `src/types/index.ts` | Alinear `Transaction.status` y `amount` con backend | 2.4 |
| `src/components/charts/index.tsx` | Corregir errores TS de formateadores | 4.1 |
| `backend/app/api/v1/endpoints/payments.py` | Conectar `PeyAdapter` en lugar de `MockPeyService` | 3.1 |
| `backend/app/api/v1/endpoints/payments.py` | Añadir `POST /payments/webhooks/pey` | 3.2 |

---

**Nota:** Esta auditoría fue de solo lectura. Ningún archivo fue modificado durante esta fase. Todos los cambios acima deben implementarse en una fase posterior, respetando las restricciones del proyecto (no duplicar endpoints, modelos ni componentes; no eliminar funcionalidades; no exponer credenciales).
