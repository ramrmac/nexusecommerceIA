# RESULTADOS PRUEBAS — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Modo:** Solo lectura — sin cobros reales, sin modificación de datos productivos  
**Fecha:** 2026-12-16  
**Backend activo:** http://127.0.0.1:8000 (verificado en vivo)  
**Frontend:** No detectado (ningún proceso en puerto 5173)

---

## 1. Health check del backend (EN VIVO)

### Prueba ejecutada
```
GET http://127.0.0.1:8000/health
```

### Resultado
```
Status: 200 OK
Body: {"status": "healthy", "app": "Nexus Affiliate Commerce AI", "version": "0.1.0", "environment": "development"}
```

### GET http://127.0.0.1:8000/health/db
```
Status: 200 OK
Body: {"status": "healthy", "database": "connected"}
```

---

## 2. Conectividad frontend-backend

### Configuración actual
- Frontend (Vite): puerto 5173 — **NO ESTÁ EN EJECUCIÓN**
- `VITE_API_BASE_URL`: `http://localhost:8001/api/v1` (desde `.env`)
- Vite proxy: `/api → http://localhost:8000`
- Backend: puerto 8000 — **ACTIVO Y RESPONDIENDO**

### Problema identificado
El `apiClient` usa `baseURL = http://localhost:8001/api/v1` directamente (no pasa por el proxy de Vite). El backend escucha en el puerto 8000. Por tanto, **las llamadas del frontend al backend fallarían por conexión rechazada** si el frontend se levantara con la configuración actual de `.env`.

---

## 3. Consulta de endpoints de pagos (EN VIVO)

### Autenticación (verificado en vivo)

| Paso | Endpoint | Resultado |
|------|----------|-----------|
| Registro | `POST /api/v1/auth/register` | `200 OK` — usuario `paytest@nexus.com`, rol `admin`, workspace `pay-ws` |
| Login | `POST /api/v1/auth/login` | `200 OK` — JWT Bearer token, expira en 1800s |

### Endpoints de pago existentes (verificados en vivo)

| Endpoint | Método | Sin auth | Con auth (JWT) |
|----------|--------|----------|----------------|
| `/api/v1/payments/cobros` | POST | 401 | **201 Created** ✅ |
| `/api/v1/payments/cobros/{reference}` | GET | 401 | **200 OK** ✅ |
| `/api/v1/payments/transactions` | GET | 401 | **200 OK** ✅ |
| `/api/v1/payments/webhooks` | GET | 401 | **200 OK** ✅ |
| `/api/v1/payments/reconciliations` | GET | 401 | **200 OK** ✅ |

### Endpoints llamados por el frontend que NO existen (verificados en vivo — 404 incluso con auth)

| Endpoint (llamado por apiClient) | Método | Resultado con auth |
|----------------------------------|--------|-------------------|
| `/api/v1/payments/reconcile` | POST | **404 Not Found** ❌ |
| `/api/v1/payments/connections` | GET | **404 Not Found** ❌ |
| `/api/v1/payments/connections/{id}/test` | POST | **404 Not Found** ❌ |

### Endpoint del backend que el frontend NO invoca

| Endpoint | Método | ¿Lo llama el frontend? |
|----------|--------|----------------------|
| `/api/v1/payments/cobros` | POST | ❌ No — no hay `apiClient.payments.createPayment` |

---

## 4. Validación de autenticación (EN VIVO)

Todos los endpoints de pagos requieren JWT Bearer token:
- Sin token: `401 Unauthorized`
- Con token válido: `200 OK` / `201 Created`
- El registro crea automáticamente un workspace para el usuario

---

## 5. Operación de cobro completa (EN VIVO)

### POST /api/v1/payments/cobros (con auth)
**Solicitud:**
```json
{"amount":1250,"currency":"MXN","payment_method":"codi_push","customer_email":"cliente@test.com","customer_name":"Cliente Test","expires_in_minutes":30}
```

**Respuesta (201):**
```json
{
  "id": "4fa58a7a-ad15-483d-a0cf-0e3782a8821f",
  "reference": "NEX-38CAE91E8B2B",
  "external_id": "pey_8819c437e382",
  "amount": 1250.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "codi_push",
  "qr_code_url": "https://api.sandbox.pey.mx/qr/NEX-38CAE91E8B2B",
  "qr_code_data": "codi://pay?amount=1250.0&currency=MXN&reference=NEX-38CAE91E8B2B",
  "payment_url": "https://sandbox.pey.mx/pay/NEX-38CAE91E8B2B",
  "expires_at": "2026-12-16T04:48:14.905519",
  "customer_email": "cliente@test.com",
  "customer_name": "Cliente Test"
}
```

### GET /api/v1/payments/cobros/{reference} (con auth)
**Primera consulta:** status = `pending`
**Segunda consulta:** status = `confirmed` (MockPeyService devuelve estado aleatorio)

El backend usa `MockPeyService` (no Pey real), por tanto los datos de `external_id`, `qr_code_url`, `payment_url` son simulados.

---

## 6. Consulta de transacciones existentes (EN VIVO)

### GET /api/v1/payments/transactions (con auth)
Respuesta: 1 transacción (la creada en la prueba anterior), paginada.

Tabla `webhook_events`: 0 registros
Tabla `reconciliaciones`: 0 registros

---

## 7. Validación de modelos y tablas (EN VIVO)

Tablas verificadas en SQLite: `transactions`, `webhook_events`, `reconciliations` entre otras.

Esquema de `transactions` (43 columnas): todas las columnas esperadas están presentes.

---

## 8. Servicio MOCK Pey (EN VIVO)

El endpoint `POST /payments/cobros` usa `MockPeyService`:
- Crea `external_id` con formato `pey_<hex>`
- Genera `qr_code_url` apuntando a `api.sandbox.pey.mx` (simulado)
- Genera `payment_url` apuntando a `sandbox.pey.mx` (simulado)
- `get_payment_status()` devuelve estado aleatorio: `pending`, `confirmed`, `failed`, `expired`

**No hay llamadas reales a la API de Pey.** `PEY_API_KEY` es `None` en el backend.

---

## 9. Build del frontend

No se ejecutó `npm run build`. Errores de TypeScript preexistentes identificados en `tsc_output.txt` en `src/components/charts/index.tsx` (9 errores en formateadores de recharts v3).

---

## 10. Resumen de resultados (EN VIVO)

| Prueba | Resultado | Bloqueante |
|--------|-----------|------------|
| Backend health check | ✅ 200 OK | No |
| DB connectivity | ✅ 200 OK | No |
| Registro + login JWT | ✅ 200 OK | No |
| POST /payments/cobros | ✅ 201 Created (mock) | No |
| GET /payments/transactions | ✅ 200 OK | No |
| GET /payments/cobros/{reference} | ✅ 200 OK | No |
| Endpoints frontend→backend compatibles | ❌ 3 endpoints inexistentes (404) + 1 no usado | **SÍ** |
| Puerto API frontend (.env) | ❌ 8001 vs 8000 real | **SÍ** |
| Integración Pey real | ❌ No configurada (MockPeyService) | **SÍ** (para producción) |
| Página de pagos frontend | ❌ No existe | **SÍ** |
| Build frontend | ⚠️ Errores TS preexistentes | No (no es de pagos) |

**Clasificación de pruebas:** El backend de pagos funciona correctamente con autenticación JWT y MockPeyService. El frontend no puede usar el flujo de pagos porque no tiene página, ni método API para crear cobros, ni configuración de puerto correcta.
