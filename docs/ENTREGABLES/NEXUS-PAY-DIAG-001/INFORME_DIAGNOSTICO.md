# INFORME DIAGNOSTICO — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Auditoría:** Flujo de pagos (Pey / CoDi)  
**Fecha:** 2026-12-16  
**Modo:** Solo lectura — sin cambios implementados  
**Clasificación final:** `FRONTEND_NO_CONECTADO` (causas secundarias: `ENDPOINTS_INEXISTENTES_O_INCOMPATIBLES`, `INTEGRACION_PEY_NO_CONFIGURADA`)  
**Evidencia:** Pruebas reales ejecutadas contra backend en `http://127.0.0.1:8000`

---

## Resumen ejecutivo

El usuario **no puede crear una solicitud de cobro desde la interfaz actual**. No existe página de pagos implementada (`/payments*` son placeholders), no hay componente de checkout, y el cliente Axios del frontend no tiene método para crear pagos (`createPayment` / `createCobro`). El backend tiene el endpoint `POST /payments/cobros` funcional en modo mock, pero el frontend no lo invoca. Además, hay incompatibilidades de endpoints entre frontend y backend, y la integración Pey no está configurada (`PEY_API_KEY` es `None` al arrancar el backend desde `backend/`).

---

## Error principal

**El frontend no puede realizar pagos porque no existe interfaz de pago ni cliente API para crear cobros.**

### Causas secundarias

1. **`FRONTEND_NO_CONECTADO`**: `src/pages/` no contiene `Payments.tsx`. Las rutas `/payments`, `/payments/transactions`, `/payments/webhooks`, `/payments/reconciliation` en `src/App.tsx` renderizan `PlaceholderPage` ("En desarrollo").
2. **`ENDPOINTS_INEXISTENTES_O_INCOMPATIBLES`**: El frontend llama a endpoints que el backend no expone (`GET /payments/connections`, `POST /payments/connections/{id}/test`, `POST /payments/reconcile`). El backend expone `POST /payments/cobros` pero el frontend no tiene método para llamarlo.
3. **`INTEGRACION_PEY_NO_CONFIGURADA`**: `PEY_API_KEY` es `None` al cargar `backend/app/core/config.py` desde el directorio `backend/` (no existe `backend/.env`). El `PeyAdapter` real (`backend/app/integrations/pey_adapter.py`) no es usado por ningún endpoint; `get_pey_service()` devuelve un `MockPeyService` simplificado.

---

## Archivos concretos que requieren corrección

| Archivo | Problema | Acción requerida |
|---------|----------|------------------|
| `src/App.tsx` | Rutas `/payments*` son `PlaceholderPage` | Implementar página de pagos real |
| `src/pages/` | No existe `Payments.tsx` ni `Checkout.tsx` | Crear componentes de pago y checkout |
| `src/services/apiClient.ts` | Falta `payments.createPayment` / `payments.createCobro`; llama a endpoints inexistentes | Añadir método para `POST /payments/cobros`; corregir o eliminar llamadas a endpoints no existentes |
| `src/types/index.ts` | Tipos de `Transaction` no coinciden con backend (`status: 'completed'` vs `'confirmed'`; `amount: Money` vs `float`) | Alinear tipos frontend-backend |
| `backend/app/api/v1/endpoints/payments.py` | `get_pey_service()` retorna `MockPeyService`, no usa `PeyAdapter` | Conectar `PeyAdapter` cuando haya credenciales |
| `backend/app/api/v1/endpoints/payments.py` | No expone `GET /payments/connections`, `POST /payments/connections/{id}/test`, `POST /payments/reconcile` | Añadir endpoints o quitar llamadas del frontend |
| `backend/app/core/config.py` | `PEY_API_KEY` leído como `None` desde `backend/` | Crear `backend/.env` o asegurar que se cargue el `.env` raíz |
| `.env` (raíz) | `VITE_API_BASE_URL=http://localhost:8001/api/v1` pero backend corre en 8000 | Alinear puerto a 8000 |

---

## Pruebas de diagnóstico ejecutadas (solo lectura)

| Prueba | Resultado |
|--------|-----------|
| Backend health check `GET /health` | `200 OK` — `{"status": "healthy", ...}` (verificado en vivo) |
| Backend DB health `GET /health/db` | `200 OK` — `{"status": "healthy", "database": "connected"}` (verificado en vivo) |
| Registro de usuario + login JWT | `200 OK` — token obtenido (verificado en vivo) |
| `POST /payments/cobros` con auth | `201 Created` — transacción creada con MockPeyService (verificado en vivo) |
| `GET /payments/transactions` con auth | `200 OK` — listado paginado con 1 transacción (verificado en vivo) |
| `GET /payments/cobros/{reference}` con auth | `200 OK` — detalle de transacción, status cambia a `confirmed` (verificado en vivo) |
| `GET /payments/webhooks` con auth | `200 OK` — `[]` (vacío, verificado en vivo) |
| `GET /payments/reconciliations` con auth | `200 OK` — `[]` (vacío, verificado en vivo) |
| `POST /payments/reconcile` (llamado por frontend) | `404 Not Found` — backend NO lo expone (verificado en vivo) |
| `GET /payments/connections` (llamado por frontend) | `404 Not Found` — backend NO lo expone (verificado en vivo) |
| `POST /payments/connections/{id}/test` (llamado por frontend) | `404 Not Found` — backend NO lo expone (verificado en vivo) |
| `PEY_API_KEY` en backend config | `None` (desde directorio `backend/`, sin `backend/.env`) |
| `PeyAdapter` instanciable | Sí, pero requiere `PEY_API_KEY` (lanza `ValueError` si falta) |
| Endpoint `POST /payments/cobros` | Existe y funciona en backend, pero NO invocado desde frontend |
| Registros creados en `transactions` | 1 registro (PENDING→CONFIRMED, provider=PEY, método=codi_push) |
| Registros en `webhook_events` | 0 |
| Registros en `reconciliations` | 0 |
| Build del frontend | No ejecutado (pendiente) |
| Frontend en ejecución | No detectado (ningún proceso en puerto 5173) |

---

## Evidencia técnica (pruebas en vivo contra backend en puerto 8000)

### Backend endpoints de pago existentes (verificados en vivo)

```
POST   /api/v1/payments/cobros              → 201 Created — crea transacción + MockPeyService
GET    /api/v1/payments/cobros/{reference}  → 200 OK — consulta transacción (status: pending→confirmed)
GET    /api/v1/payments/transactions        → 200 OK — listado paginado
GET    /api/v1/payments/webhooks            → 200 OK — [] (vacío)
GET    /api/v1/payments/reconciliations     → 200 OK — [] (vacío)
```

### Endpoints que el frontend llama pero el backend NO expone (verificados en vivo — 404)

```
POST   /api/v1/payments/reconcile           → 404 Not Found
GET    /api/v1/payments/connections         → 404 Not Found
POST   /api/v1/payments/connections/{id}/test → 404 Not Found
```

### Endpoint que el backend expone pero el frontend NO llama

```
POST   /api/v1/payments/cobros              → Existe y funciona, pero sin método en apiClient
```

### Transacción creada en vivo (registro en BD)

| Campo | Valor |
|-------|-------|
| reference | `NEX-38CAE91E8B2B` |
| external_id | `pey_8819c437e382` |
| amount | 1250.0 MXN |
| provider | `pey` |
| status | `pending` → `confirmed` (tras segunda consulta) |
| payment_method | `codi_push` |
| qr_code_url | `https://api.sandbox.pey.mx/qr/NEX-38CAE91E8B2B` |
| payment_url | `https://sandbox.pey.mx/pay/NEX-38CAE91E8B2B` |
| is_simulated | 0 |

### Registro de usuario y autenticación (verificado en vivo)

- Registro: `POST /api/v1/auth/register` → 200 OK (usuario `paytest@nexus.com`, rol `admin`, workspace `pay-ws`)
- Login: `POST /api/v1/auth/login` → 200 OK (JWT Bearer token, expira en 1800s)
- Todos los endpoints de pago requieren JWT (sin token: 401 Unauthorized)

---

## Clasificación final

**`FRONTEND_NO_CONECTADO`**

No se puede realizar ningún pago desde la interfaz. No hay página de pagos, no hay formulario de checkout, no hay método API para crear cobros, y las rutas existentes son placeholders. Incluso si se creara la página, el cliente Axios no tiene el método `POST /payments/cobros` y hay endpoints inexistentes llamados desde el frontend.

---

## Riesgos no corregidos

- Credenciales `PEY_API_KEY` en `.env` raíz con entorno `production` — no subir a repositorio público.
- `PEY_API_KEY` no es leído por el backend al arrancar desde `backend/` (falta `backend/.env`).
- `PeyAdapter` real existe pero no está conectado; se usa `MockPeyService` que devuelve estados aleatorios sin llamar a Pey real.
