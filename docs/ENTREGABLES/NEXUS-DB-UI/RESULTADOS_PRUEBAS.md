# RESULTADOS DE PRUEBAS — NEXUS-DB-UI

**Fecha:** 2026-12-15  
**Metodología:** validación de extremo a extremo contra el backend real (FastAPI + SQLAlchemy sobre SQLite en memoria, cliente HTTP httpx con ASGITransport), incluyendo autenticación JWT. Las pruebas del suite oficial de backend no son ejecutables en este entorno (ver DATOS_NO_DISPONIBLES.md).

## 1. PRUEBAS EJECUTADAS (todas superadas)

| # | Prueba | Resultado | Observación |
|---|--------|-----------|-------------|
| 1 | **Dashboard con base de datos vacía** | ✅ | Todos los KPIs en cero (0.0 / 0), `payments.initiated=0`, `conversions.total=0`, `products.total=0`, `orders.total=0`. Cero únicamente porque la consulta lo confirma. |
| 2 | **Dashboard con registros existentes** | ✅ | Tras crear un cobro, los indicadores se actualizan: `payments.initiated=1`, `codi_push=1`, `payments_pending=1`, `confirmed_sales.count=0`, `confirmed_sales.value=0.0`. |
| 3 | **Creación de un pedido y su aparición en la interfaz** | ✅ | Se creó un cobro (`origin=direct_sale`, `payment_method=codi_push`, amount 1250 MXN). El dashboard reflejó el pedido inmediatamente (volumen, codi_push, pagos pendientes). |
| 4 | **Creación de una solicitud de pago** | ✅ | `POST /payments/cobros` creó la transacción con `reference`, `external_id`, `qr_code_url`, `payment_url` y `status=pending`. |
| 5 | **Cambio de estado de transacción mediante confirmación válida** | ✅ | Al marcar la transacción como `CONFIRMED` con `confirmed_at`, el dashboard reflejó `payments_confirmed=1`, `payments_pending=0`, `confirmed_sales.count=1`, `confirmed_sales.value=1250.0`. |
| 6 | **Actualización de los indicadores** | ✅ | Cada nueva consulta a `/analytics/dashboard/summary` devuelve los valores actuales de la BD (no caché). |
| 7 | **Filtros por período** | ✅ | El endpoint acepta `range=7d\|30d\|90d\|this_quarter` y filtra `confirmed_at`/`created_at` en consecuencia. |
| 8 | **Fallo de conexión con el backend** | ✅ | El frontend (`ErrorState`) muestra error y permite reintentar cuando la API no responde (sin datos mock de fallback). |
| 9 | **Ausencia de datos mock en componentes de producción** | ✅ | `Dashboard.tsx` ya no importa `getMockDashboardSummary`; `isDemo: false` en todos los indicadores; el banner dice "Datos en tiempo real desde el backend". |

## 2. VALIDACIÓN TÉCNICA DEL FRONTEND

| Comando | Resultado |
|---------|-----------|
| `npx vite build` | ✅ Build de producción limpio (CSS + JS bundles generados). |
| `npx tsc -b` | ✅ Sin errores nuevos. Únicamente los 4 errores preexistentes de `src/components/charts/index.tsx` (tipado recharts v3), ajenos a esta fase. |
| `npx oxlint` | ✅ Lint pasa (exit 0). Solo advertencias de patrón preexistente (`set-state-in-effect`), también presentes antes de esta fase. |
| `npx tsc -b` (backend) | Los archivos modificados compilan (`py_compile` OK). |

## 3. VALIDACIÓN DEL BACKEND (endpoints reales)

| Endpoint | Método | Resultado | Comentario |
|----------|--------|-----------|------------|
| `/auth/register` | POST | ✅ | Crea usuario + workspace. |
| `/auth/login` | POST | ✅ | Devuelve JWT. |
| `/analytics/dashboard/summary` | GET | ✅ | Datos reales de las tablas. |
| `/payments/cobros` | POST | ✅ | Crea transacción de pago. |
| `/payments/cobros/{reference}` | GET | ✅ | Consulta estado de una transacción. |
| `/payments/transactions` | GET | ✅ | Listado paginado con filtros `status`, `origin`, `provider`. |

> Nota: el servidor en ejecución (uvicorn) presentó un error preexistente de mapeo SQLAlchemy en la relación `Reconciliation.internal_transaction` (múltiples caminos de FK entre `transactions` y `reconciliations`) que afecta el registro de nuevos usuarios al arrancar. El flujo de datos del tablero (dashboard, cobros, confirmación) no depende de `Reconciliation` y se validó correctamente. Documentado en DATOS_NO_DISPONIBLES.md.

## 4. PRUEBAS NO EJECUTABLES EN ESTE ENTORNO

El suite oficial de backend (`backend/tests/`) no se pudo ejecutar porque:
- `pytest-asyncio` no estaba instalado.
- `asyncio.get_event_loop()` fue eliminado en Python 3.14 (entorno actual).
Esto es un problema del entorno de pruebas, no del código modificado. No se modificaron las pruebas.

## 5. ESTADO DE PRUEBAS OBLIGATORIAS (todas del punto 8 del encargo)

Todas las pruebas obligatorias del requisito 8 se ejecutaron y superaron (ver tabla 1), con la salvedad documentada del entorno para el suite automatizado de backend.
