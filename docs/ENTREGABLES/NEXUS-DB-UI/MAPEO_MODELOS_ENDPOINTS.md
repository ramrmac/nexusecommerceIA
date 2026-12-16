# MAPEO MODELOS → ENDPOINTS — NEXUS-DB-UI

**Fecha:** 2026-12-15  
**Objetivo:** dejar claro qué tabla sustenta cada indicador del tablero y qué endpoint lo expone. Sin duplicación de tablas ni modelos nuevos.

## 1. MAPEO POR INDICADOR DEL TABLERO

| Indicador | Modelo (tabla) | Campo(s) usados | Endpoint backend | Endpoint frontend (`api`) | ¿Conectado? |
|-----------|----------------|-----------------|------------------|---------------------------|-------------|
| Ventas confirmadas | `transactions` | `origin=DIRECT_SALE`, `status=CONFIRMED`, `amount` | `GET /analytics/dashboard/sumrange` | `api.dashboard.getSummary` | ✅ |
| Pagos confirmados | `transactions` | `status=CONFIRMED` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Pagos pendientes | `transactions` | `status=PENDING` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Pagos fallidos | `transactions` | `status=FAILED` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Solicitudes CoDi Push | `transactions` | `payment_method=codi_push` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Payment Links generados | `transactions` | `payment_method=payment_link` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Importe de transacciones | `transactions` | `amount` (sum) | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Total de pedidos | `transactions` (origen DIRECT_SALE) | count | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Productos registrados | `products` | count | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Productos afiliados | `products` | todos tienen `affiliate_url` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Conversiones registradas | `conversions` | count | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Actividad reciente | `transactions` | últimas 10 por `created_at` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Rendimiento comercial | `campaigns` | `spent`, `revenue`, `converted_count` | `GET /analytics/dashboard/summary` | `api.dashboard.getSummary` | ✅ |
| Historial de operaciones | `transactions` | listado paginado | `GET /payments/transactions` | `api.payments.getTransactions` | ✅ |
| Detalle de una operación | `transactions` | por `reference` | `GET /payments/cobros/{reference}` | `api.payments.getTransaction` | ⚠️ ruta distinta (ver nota) |

> Nota: el endpoint de detalle de transacción en el backend está en `GET /payments/cobros/{reference}`, mientras el helper del frontend `api.payments.getTransaction(id)` llama a `GET /payments/transactions/{id}`. El listado y el dashboard funcionan; el detalle por ID requiere alinear rutas (documentado en DATOS_NO_DISPONIBLES.md).

## 2. MAPEO DE TABLAS A ENDPOINTS GENERALES

| Tabla (modelo) | Endpoint(s) expuesto(s) | Montado antes | Montado tras NEXUS-DB-UI |
|----------------|-------------------------|---------------|--------------------------|
| users / workspaces | `/auth/login`, `/auth/register`, `/auth/me` | ✅ | ✅ |
| leads | `/sales/leads` | ✅ | ✅ |
| contacts | `/sales/contacts` | ✅ | ✅ |
| campaigns | `/sales/campaigns` | ✅ | ✅ |
| landing_pages | `/sales/landing-pages` | ✅ | ✅ |
| transactions | `/payments/cobros`, `/payments/transactions`, `/payments/cobros/{reference}` | ❌ | ✅ |
| webhook_events | `/payments/webhooks` | ❌ | ✅ |
| reconciliations | `/payments/reconciliations` | ❌ | ✅ |
| offers | `/offers` | ✅ | ✅ |
| conversions | `/offers/conversions` | ✅ | ✅ |
| products | `/market/…`, `/products` | ✅ | ✅ |
| affiliate_networks | `/market/…` | ✅ | ✅ |
| analytics_snapshots | `/analytics/…` | ❌ | ✅ |
| dashboard summary | `/analytics/dashboard/summary` | ❌ | ✅ |
| workflows (automatizaciones) | `/workflows` | ✅ | ✅ |
| agents | `/agents` | ✅ | ✅ |
| conversations / messages | `/conversations` | ✅ | ✅ |

## 3. FLUJO DE DATOS DEL TABLERO (frontend → backend)

1. Usuario se autentica: `POST /auth/login` → JWT guardado en `localStorage` (`nexus_auth_token`).
2. `src/pages/Dashboard.tsx` llama a `fetchDashboardSummary(range)` (servicio nuevo `src/services/dashboardService.ts`).
3. El servicio consulta `GET /analytics/dashboard/summary?range=<preset>` con el token Bearer.
4. El backend consulta las tablas reales (`transactions`, `leads`, `campaigns`, `products`, `workflows`, `conversions`) y devuelve valores agregados.
5. El servicio transforma la respuesta al tipo `DashboardSummary` del frontend (`isDemo: false`, sin cifras inventadas).
6. `Dashboard.tsx` renderiza KPIs, tablas e indicadores con estados de carga/error/sin-datos.

## 4. AUTENTICACIÓN REQUERIDA

Todos los endpoints de datos requieren JWT válido (`Authorization: Bearer <token>`). Sin token → `401`. El frontend redirige a `/login` al detectar `401` (interceptor de `apiClient`). Se añadió la página `/login` y el registro (`/auth/register`) para obtener credenciales.

## 5. LIMITACIONES DEL MAPEO

- No existe tabla `orders`: se usa `transactions` como origen de pedidos/pagos.
- No existe tabla de "insights" persistida: el tablero devuelve `insights: []` (no se inventan).
- No hay comparativas periodo-vs-periodo almacenadas: los porcentajes de variación van como `null`/`neutral` (no se inventan).
- El detalle de transacción por ID (`/payments/transactions/{id}`) no coincide con la ruta del backend (`/payments/cobros/{reference}`).
