# CAMBIOS IMPLEMENTADOS — NEXUS-DB-UI

**Fecha:** 2026-12-15  
**Objetivo:** eliminar datos mock del tablero y conectar todos los indicadores a información real del backend.

**Reglas cumplidas:** no se inventaron ventas, pedidos, transacciones, porcentajes ni comisiones; no se mantuvieron arrays de demostración como fuente del tablero; no se usaron datos mock cuando falló la API; no se creó tabla duplicada ni se modificó modelo sin justificación; no se eliminó ruta ni funcionalidad.

## 1. CAMBIOS EN BACKEND

### `backend/app/api/v1/router.py`
- Se importaron y montaron los routers que faltaban:
  - `payments.router` con prefijo `/payments` (cobros, transacciones, webhooks, reconciliaciones).
  - `analytics.router` con prefijo `/analytics` (resumen del tablero, snapshots, reportes, embudos).
- Antes: ni `/payments` ni `/analytics` estaban disponibles.

### `backend/app/api/v1/endpoints/analytics.py`
- Se añadió la importación faltante `from app.core.config import get_settings` + `settings = get_settings()` (se usaba `settings` sin importarlo → NameError en `/dashboard/summary`).
- Se mejoró `get_dashboard_summary` para que devuelva exclusivamente datos reales de la DB, agregando los indicadores que faltaban:
  - Pagos: iniciados, confirmados, fallidos, pendientes, volúmenes, CoDi Push, Payment Links.
  - Ventas confirmadas (origen DIRECT_SALE).
  - Conversiones registradas, verificadas, pendientes (tabla `conversions`).
  - Productos registrados y afiliados (tabla `products`).
  - Órdenes (transacciones directas) e ingresos confirmados.
- Se eliminaron los "insights" inventados (se devuelve `[]`; no hay tabla de insights persistida).
- Las variaciones periodo-vs-periodo van como `neutral` / `null` (no se inventan porcentajes).
- Respuesta incluye `payments`, `conversions`, `products`, `orders`, `date_range`.

### `backend/app/api/v1/endpoints/payments.py`
- Se añadió la importación faltante `from datetime import datetime, timedelta, timezone` (se usaba `datetime` sin importarlo → NameError al crear cobro o consultar estado).
- Se renombró la ruta del listado de transacciones de `""` (vacía, no alcanzable) a `"/transactions"` para que coincida con lo que consume el frontend (`GET /payments/transactions`).

## 2. CAMBIOS EN FRONTEND

### `src/services/dashboardService.ts` (nuevo)
- Servicio de datos reales del dashboard. Consulta exclusivamente `GET /analytics/dashboard/summary`.
- Transforma la respuesta del backend al tipo `DashboardSummary` del frontend (KPIs, campañas, productos afiliados, automatizaciones, actividad reciente, integraciones).
- `isDemo: false` siempre. Nunca usa `mockData` ni datos inventados.
- Lanza error si la API no responde (sin fallback a mock).

### `src/pages/Dashboard.tsx`
- Se reemplazó `getMockDashboardSummary` (mockData) por `fetchDashboardSummary` (servicio real).
- Se eliminó el uso de datos de demostración como fuente del tablero.
- Se añadieron estados visuales diferenciados:
  - `CARGANDO`: esqueletos mientras se consulta el backend.
  - `ERROR_CONEXION`: `ErrorState` con opción de reintentar si falla la API.
  - `SIN_DATOS / DATOS_DISPONIBLES`: el tablero renderiza los valores reales (ceros únicamente si la consulta confirma cero; tablas vacías muestran "Sin resultados").
  - `DATOS_PARCIALES`: se renderizan los indicadores que sí obtuvo la API.
- Se reemplazó el banner "Datos simulados (modo demo)" por "Datos en tiempo real desde el backend".

### `src/pages/Login.tsx` (nuevo)
- Página de autenticación (login y registro) porque todos los endpoints de datos requieren JWT.
- Guarda el token en `localStorage` (`nexus_auth_token`) que `apiClient` ya envía como `Authorization: Bearer`.
- Redirige a `/dashboard` tras autenticarse.

### `src/App.tsx`
- Guardia de autenticación: sin token solo es posible acceder a `/login`; con token, `/login` redirige a `/dashboard`.
- Ruta `/login` añadida.

### `src/layouts/MainLayout.tsx`
- Se añadió `useNavigate` y un botón "Cerrar sesión" (elimina el token y redirige a `/login`).
- Se corrigió la importación del icono de logout.

### `src/components/ui/Icon.tsx` (nuevo en NEXUS-UI-001, se reusa aquí)
- Se añadió el mapeo del icono `logout` (`Lucide.LogOut`).

## 3. ARCHIVOS MODIFICADOS

Backend:
1. `backend/app/api/v1/router.py` — montar payments y analytics.
2. `backend/app/api/v1/endpoints/analytics.py` — import settings + resumen real completo.
3. `backend/app/api/v1/endpoints/payments.py` — import datetime + ruta /transactions.

Frontend:
4. `src/services/dashboardService.ts` — nuevo, datos reales.
5. `src/pages/Dashboard.tsx` — consumo real, estados carga/error/vacío.
6. `src/pages/Login.tsx` — nuevo, autenticación JWT.
7. `src/App.tsx` — guardia de auth + ruta /login.
8. `src/layouts/MainLayout.tsx` — logout.
9. `src/components/ui/Icon.tsx` — icono logout.

## 4. ARCHIVOS SIN CAMBIOS (por regla de conservación)
Backend: modelos, `mockData` (se conserva pero ya no es fuente del tablero), otros endpoints, `.env`.  
Frontend: `mockData.ts`, `apiClient.ts` (ya estaba en modo real por `VITE_USE_MOCK_DATA=false`), tipos, componentes UI, páginas placeholder, gráficos (recharts).

## 5. NUEVAS DEPENDENCIAS
Ninguna nueva dependencia de frontend ni de pago. Se usaron dependencias ya presentes: `axios`, `lucide-react`, `tailwindcss`, `react-router-dom`.
