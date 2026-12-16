# AUDITORIA INICIAL — NEXUS-PAY-004

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-004 — Implementación módulo de pagos frontend y conexión API  
**Fecha:** 2026-12-16  
**Estado:** Auditoría completada, lista para implementación  

---

## 1. Raíz del repositorio

`I:/PROYECTOS/nexuscommerceIA`

Estructura principal:
- `src/` — Frontend React + TypeScript + Vite
- `backend/` — Backend FastAPI + SQLAlchemy + SQLite
- `docs/ENTREGABLES/NEXUS-PAY-DIAG-001/` — Auditoría previa (diagnóstico)

---

## 2. Estado del frontend

### Puerto y configuración
Archivo: `.env` (raíz)
```
VITE_API_BASE_URL=http://localhost:8001/api/v1
VITE_USE_MOCK_DATA=false
```
**Problema:** El backend escucha en puerto **8000**, pero el frontend está configurado para llamar al **8001**. El proxy de Vite (`vite.config.ts`) apunta a `http://localhost:8000`, pero `apiClient` usa `baseURL` directamente sin pasar por el proxy.

### Cliente API (`src/services/apiClient.ts`)
Objeto `payments` actual:
| Método | Endpoint llamado | ¿Existe en backend? |
|--------|-----------------|---------------------|
| `getTransactions` | `GET /payments/transactions` | ✅ Sí |
| `getTransaction` | `GET /payments/transactions/{id}` | ❌ No (backend usa `/payments/cobros/{reference}`) |
| `getWebhooks` | `GET /payments/webhooks` | ✅ Sí |
| `reconcile` | `POST /payments/reconcile` | ❌ No (404 confirmado en vivo) |
| `getConnections` | `GET /payments/connections` | ❌ No (404 confirmado en vivo) |
| `testConnection` | `POST /payments/connections/{id}/test` | ❌ No (404 confirmado en vivo) |

**Faltante:** No existe `createCobro` / `createPayment` para `POST /payments/cobros`.

### Páginas de pago
Archivo: `src/App.tsx`
- Rutas `/payments`, `/payments/transactions`, `/payments/webhooks`, `/payments/reconciliation` → todas renderizan `PlaceholderPage`
- No existe `src/pages/Payments.tsx`

### Layout y navegación
Archivo: `src/layouts/MainLayout.tsx`
- El sidebar ya tiene el grupo "Pagos" con las 4 rutas configuradas
- Icono `account_balance` para `/payments`, `receipt` para transacciones, etc.

### Tipos (`src/types/index.ts`)
Interfaz `Transaction` actual:
- `amount: Money` (objeto `{amount, currency}`) — backend devuelve `float`
- `status: 'pending' \| 'processing' \| 'completed' \| ...` — backend usa `'confirmed'`, no `'completed'`
- `isDemo: boolean` — backend tiene `is_simulated: boolean`
- Faltan campos: `payment_method`, `qr_code_url`, `payment_url`, `expires_at`, `is_simulated`

---

## 3. Estado del backend

### Puerto y salud
- Puerto: **8000** (verificado en vivo)
- `GET /health` → `200 OK`
- `GET /health/db` → `200 OK` (SQLite conectado)

### Endpoints de pago existentes (verificados en vivo con JWT)
| Método | Endpoint | Código | Nota |
|--------|----------|--------|------|
| POST | `/api/v1/payments/cobros` | 201 | Crea transacción con MockPeyService |
| GET | `/api/v1/payments/cobros/{reference}` | 200 | Consulta por referencia, filtra por workspace |
| GET | `/api/v1/payments/transactions` | 200 | Listado paginado, filtra por workspace |
| GET | `/api/v1/payments/webhooks` | 200 | Lista webhooks (vacío) |
| GET | `/api/v1/payments/reconciliations` | 200 | Lista conciliaciones (vacío) |

### Endpoints que el frontend llama pero NO existen (404 confirmados en vivo)
- `POST /payments/reconcile`
- `GET /payments/connections`
- `POST /payments/connections/{id}/test`

### Autenticación
- Todos los endpoints de pago requieren JWT Bearer token
- Sin token: `401 Unauthorized`
- Registro/login funcionan en `/api/v1/auth/register` y `/api/v1/auth/login`
- Filtrado por `workspace_id` (aislamiento por organización)

### Modelo `Transaction` (`backend/app/models/payment.py`)
Campos relevantes: `reference`, `external_id`, `amount` (float), `currency`, `status` (enum), `payment_method`, `qr_code_url`, `payment_url`, `expires_at`, `customer_email`, `customer_phone`, `customer_name`, `is_simulated` (bool, default False), `workspace_id`, `provider_response`

### MockPeyService (`backend/app/api/v1/endpoints/payments.py`)
**PROBLEMA CRÍTICO (FASE 4):**
- `get_payment_status()` devuelve `random.choice(["pending", "confirmed", "failed", "expired"])` — estado aleatorio en cada consulta
- `create_payment()` devuelve datos simulados sin llamar a Pey real
- `is_simulated` no se establece en `True` al crear transacciones vía mock

### PeyAdapter (`backend/app/integrations/pey_adapter.py`)
- Implementación real de CoDi Push y Payment Links existe
- **No está conectada** a ningún endpoint
- `get_pey_service()` retorna `MockPeyService()`, no `PeyAdapter`
- `PEY_API_KEY` es `None` al cargar config desde `backend/` (no existe `backend/.env`)

---

## 4. Configuración de puertos y proxy

| Elemento | Valor actual | Valor correcto |
|----------|-------------|----------------|
| Backend puerto | 8000 | 8000 |
| `VITE_API_BASE_URL` | `http://localhost:8001/api/v1` | `http://localhost:8000/api/v1` |
| Vite proxy `/api` | `http://localhost:8000` | correcto |
| apiClient baseURL | Usa `VITE_API_BASE_URL` directamente (no pasa por proxy) | Debe coincidir con backend |

---

## 5. Almacenamiento y transmisión JWT

- Token guardado en `localStorage` bajo clave `nexus_auth_token`
- Interceptor de request de axios añade `Authorization: Bearer <token>`
- Interceptor de response: en 401 limpia token y redirige a `/login`
- `hasToken()` controla acceso: sin token solo `/login`

---

## 6. Filtrado por usuario y organización

Todos los endpoints de pago filtran por `workspace_id`:
```python
workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
query = select(Transaction).where(Transaction.workspace_id == workspace_id)
```
Esto garantiza aislamiento por organización. Un usuario no puede ver transacciones de otro workspace.

---

## 7. Resumen de problemas identificados (FASE 0)

| # | Problema | Severidad | Archivo |
|---|----------|-----------|---------|
| 1 | Puerto incorrecto en `.env` (8001 vs 8000) | Crítico | `.env` |
| 2 | No existe `src/pages/Payments.tsx` | Crítico | `src/pages/` |
| 3 | Rutas `/payments*` usan PlaceholderPage | Crítico | `src/App.tsx` |
| 4 | Falta `apiClient.payments.createCobro()` | Crítico | `src/services/apiClient.ts` |
| 5 | `getTransaction` llama a endpoint inexistente (`/payments/transactions/{id}`) | Crítico | `src/services/apiClient.ts` |
| 6 | Llamadas a endpoints inexistentes (reconcile, connections, testConnection) | Alto | `src/services/apiClient.ts` |
| 7 | Tipos `Transaction` desalineados con backend (amount: Money vs float, status: completed vs confirmed) | Alto | `src/types/index.ts` |
| 8 | `MockPeyService.get_payment_status()` devuelve estado aleatorio | Crítico (seguridad) | `backend/app/api/v1/endpoints/payments.py` |
| 9 | `is_simulated` no se establece en True al usar mock | Alto | `backend/app/api/v1/endpoints/payments.py` |
| 10 | `get_pey_service()` usa MockPeyService, no PeyAdapter | Medio | `backend/app/api/v1/endpoints/payments.py` |

---

## 8. Plan de implementación (resumen)

**FASE 1:** Corregir `.env` (puerto 8000)  
**FASE 2:** Actualizar `apiClient.ts` (añadir createCobro, fix getTransaction, eliminar endpoints inexistentes)  
**FASE 3:** Alinear tipos en `src/types/index.ts`  
**FASE 4:** Crear `src/pages/Payments.tsx`  
**FASE 5:** Corregir backend `payments.py` (MockPeyService estable, is_simulated=True)  
**FASE 6:** Actualizar rutas en `src/App.tsx`  
**FASE 7:** Integrar en sidebar (ya existe)  
**FASE 8:** Pruebas E2E y documentación  
