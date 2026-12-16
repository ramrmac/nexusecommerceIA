# CONFIGURACION Y ENDPOINTS — NEXUS-PAY-DIAG-001

**Proyecto:** Nexus Affiliate Commerce AI  
**Modo:** Solo lectura  

---

## 1. Comparación de archivos de configuración

### .env (raíz del proyecto)

```
VITE_API_BASE_URL=http://localhost:8001/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true

PEY_API_KEY=sk_live_oq-iYyhrHAVzwHnkEzwPX8LaU2uru6I_
PEY_BASE_URL=https://api.pey.mx
PEY_WEBHOOK_SECRET=
PEY_ENVIRONMENT=production
PEY_SUCCESS_URL=http://localhost:5174/payment/success
PEY_BACK_URL=http://localhost:5174/payment/cancel
PEY_WEBHOOK_ENABLED=false
PEY_WEBHOOK_PUBLIC_URL=
```

### backend/.env
**No existe.** El backend al arrancar desde el directorio `backend/` no encuentra `.env` y usa los valores por defecto de `config.py`.

### vite.config.ts
```typescript
server: {
  port: 5173,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
},
```

### backend/app/core/config.py (valores por defecto)
```python
API_V1_PREFIX: str = "/api/v1"
DATABASE_URL: str = "sqlite+aiosqlite:///./nexus.db"
CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
PEY_API_KEY: Optional[str] = None
PEY_BASE_URL: str = "https://api.sandbox.pey.mx"
PEY_SANDBOX: bool = True
ENVIRONMENT: str = "development"
DEBUG: bool = True
```

---

## 2. Configuración realmente utilizada al ejecutar

### Frontend
- Puerto: **5173** (Vite)
- `VITE_API_BASE_URL`: **`http://localhost:8001/api/v1`** (desde `.env`)
- `VITE_USE_MOCK_DATA`: **false** (modo real)
- Proxy Vite: `/api → http://localhost:8000`

**Problema:** `apiClient` usa `baseURL = VITE_API_BASE_URL = http://localhost:8001/api/v1` directamente, **sin pasar por el proxy de Vite**. Las llamadas irían al puerto 8001, pero el backend corre en **8000**. Esto causa fallos de conexión en desarrollo.

### Backend
- Puerto: **8000** (FastAPI/uvicorn)
- `PEY_API_KEY`: **None** (no se carga `.env` desde `backend/`)
- `PEY_BASE_URL`: `https://api.sandbox.pey.mx` (sandbox, por defecto)
- CORS: permite `http://localhost:5173` y `http://127.0.0.1:5173`

---

## 3. Matriz de puertos y URLs

| Componente | Puerto | URL base | Notas |
|------------|--------|----------|-------|
| Frontend (Vite) | 5173 | `http://localhost:5173` | Dev server |
| Frontend API base | — | `http://localhost:8001/api/v1` | Desde `.env` — **puerto equivocado** |
| Vite proxy | — | `/api → http://localhost:8000` | No usado por apiClient (usa baseURL directo) |
| Backend (FastAPI) | 8000 | `http://localhost:8000` | API real |
| Backend API v1 | — | `http://localhost:8000/api/v1` | Prefijo de rutas |
| Pey (sandbox) | — | `https://api.sandbox.pey.mx` | No alcanzable desde mock |
| Pey (live) | — | `https://api.pey.mx` | En .env pero no usado |

---

## 4. Endpoints del backend relacionados con pagos

### Endpoints EXISTENTES (verificados en código)

| Método | Path completo | Función | Autenticación |
|--------|--------------|---------|---------------|
| POST | `/api/v1/payments/cobros` | `create_cobro` | JWT requerido |
| GET | `/api/v1/payments/cobros/{reference}` | `get_cobro_status` | JWT requerido |
| GET | `/api/v1/payments/transactions` | `list_transactions` | JWT requerido |
| GET | `/api/v1/payments/webhooks` | `list_webhook_events` | JWT requerido |
| GET | `/api/v1/payments/reconciliations` | `list_reconciliations` | JWT requerido |
| GET | `/health` | `health_check` | Público |
| GET | `/health/db` | `health_check_db` | Público |

### Endpoints LLAMADOS POR EL FRONTEND PERO INEXISTENTES EN BACKEND

| Método | Path (llamado por apiClient) | Usado en | Estado |
|--------|------------------------------|----------|--------|
| POST | `/api/v1/payments/reconcile` | `apiClient.payments.reconcile` | ❌ No existe |
| GET | `/api/v1/payments/connections` | `apiClient.payments.getConnections` | ❌ No existe |
| POST | `/api/v1/payments/connections/{id}/test` | `apiClient.payments.testConnection` | ❌ No existe |

### Endpoint del backend que el frontend NO llama

| Método | Path | Notas |
|--------|------|-------|
| POST | `/api/v1/payments/cobros` | No hay `apiClient.payments.createPayment` ni equivalente |

---

## 5. Configuración CORS

Orígenes permitidos: `http://localhost:5173`, `http://127.0.0.1:5173`

El frontend corre en `:5173`, por lo que CORS está correctamente configurado para el frontend actual. Sin embargo, como `apiClient` usa `baseURL` directo a `:8001` (no través del proxy), las peticiones van a un servidor que no existe en ese puerto, independientemente de CORS.

---

## 6. Configuración del cliente Axios

Archivo: `src/services/apiClient.ts`

```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
const USE_MOCK_DATA = import.meta.env.VITE_USE_MOCK_DATA !== 'false';
```

- `baseURL`: `http://localhost:8001/api/v1` (desde `.env`)
- `timeout`: 30000 ms
- Headers: `Content-Type: application/json`
- Interceptor request: añade `Authorization: Bearer <token>` desde `localStorage`
- Interceptor response: en 401 limpia token y redirige a `/login`
- `mockMode`: `true` (porque `USE_MOCK_DATA` defaults to `true` when not explicitly `false`; pero `.env` dice `false`)

**Nota:** `VITE_USE_MOCK_DATA=false` en `.env` debería desactivar mock mode, pero `apiClient` lee `import.meta.env.VITE_USE_MOCK_DATA !== 'false'` — con el valor `"false"` (string), esto evalúa a `false`, así que mockMode está desactivado correctamente.

Sin embargo, como `baseURL` apunta al puerto 8001 (equivocado), las llamadas fallan incluso con mock desactivado.

---

## 7. Variables relacionadas con Pey

| Variable | Donde se define | Valor efectivo | Problema |
|----------|----------------|----------------|----------|
| `PEY_API_KEY` | `.env` raíz | `sk_live_...` | No cargado por backend desde `backend/` |
| `PEY_API_KEY` | `config.py` default | `None` | Valor efectivo cuando se ejecuta desde backend/ |
| `PEY_BASE_URL` | `.env` raíz | `https://api.pey.mx` | Live, pero backend default es sandbox |
| `PEY_BASE_URL` | `config.py` default | `https://api.sandbox.pey.mx` | Sandbox |
| `PEY_SANDBOX` | `config.py` default | `True` | Inconsistente con `.env` (production) |
| `PEY_WEBHOOK_SECRET` | `.env` raíz | (vacío) | No configurado |
| `PEY_WEBHOOK_SECRET` | `config.py` default | `None` | Requerido para verificación de webhooks |

---

## 8. Resumen de problemas de configuración

1. **Puerto mismatch**: `.env` dice 8001, Vite proxy apunta a 8000, backend corre en 8000. El frontend llama a 8001 directamente.
2. **PEY_API_KEY no cargada**: No existe `backend/.env`; el backend desde `backend/` lee `PEY_API_KEY=None`.
3. **PEY_BASE_URL inconsistente**: `.env` apunta a live (`api.pey.mx`), backend default usa sandbox (`api.sandbox.pey.mx`).
4. **PEY_ENVIRONMENT=production** en `.env` pero sin credenciales de producción válidas ni sandbox configurado correctamente.
5. **PEY_WEBHOOK_SECRET vacío**: No se puede verificar webhooks de Pey.
