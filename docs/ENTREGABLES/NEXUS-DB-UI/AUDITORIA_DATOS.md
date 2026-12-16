# AUDITORÍA DE DATOS — NEXUS-DB-UI

**Fecha:** 2026-12-15  
**Alcance:** Modelo de datos, tablas, relaciones, repositorios/servicios, endpoints y persistencia del backend de Nexus Affiliate Commerce AI.

## 1. BASE DE DATOS Y MOTORES

| Elemento | Valor |
|----------|-------|
| Motor (desarrollo) | SQLite (`sqlite+aiosqlite:///./nexus.db`) |
| Motor (pruebas) | SQLite en memoria (`sqlite+aiosqlite:///:memory:`) |
| ORM | SQLAlchemy 2.x async (DeclarativeBase) |
| Sesión | `AsyncSessionLocal` (async), `get_db` dependency |
| Inicialización | `Base.metadata.create_all` en el lifespan de la app |

## 2. MODELOS Y TABLAS PERSISTIDAS

Todos los modelos heredan de `BaseModel` (UUID pk + `created_at`/`updated_at`). Tablas relevantes para el dashboard:

### Pagos y transacciones (`app/models/payment.py`)
- **transactions**: `reference`, `external_id`, `amount`, `currency`, `net_amount`, `origin` (AFFILIATE/DIRECT_SALE/MANUAL), `provider` (PEY/CODI/…), `status` (PENDING/PROCESSING/CONFIRMED/FAILED/EXPIRED/REFUNDED/DISPUTED/CANCELLED), `payment_method` (codi_push/payment_link/codi_qr/card/other), `confirmed_at`, `customer_email/phone/name`, `affiliate_network`, `affiliate_product_id`, `tracking_id`, `is_simulated`, `workspace_id`.
- **webhook_events**: log de eventos de proveedor (Pey/CoDi).
- **reconciliations**: conciliación interna vs proveedor.

### Ofertas y conversiones (`app/models/offer.py`)
- **offers**: `offer_type` (AFFILIATE/DIRECT), `status`, `commission_rate`, `clicks_count`, `conversions_count`, `revenue_generated`, `commissions_verified`, `product_id`, `workspace_id`.
- **conversions**: `amount`, `commission_amount`, `status` (PENDING/VERIFIED/REJECTED/EXPIRED), `commission_verified`, `verification_source`, `offer_id`, `lead_id`, `workspace_id`.

### Productos y afiliación (`app/models/market.py`)
- **products**: `name`, `price`, `currency`, `commission_rate`, `commission_type`, `epc`, `conversion_rate`, `clicks_count`, `conversions_count`, `revenue_generated`, `trend`, `status`, `affiliate_url`, `network_id`, `workspace_id`.
- **affiliate_networks**, **market_opportunities**, **product_evaluations**.

### Ventas/CRM (`app/models/sales.py`)
- **leads**: email, status, pipeline_stage, estimated_value, source, `workspace_id`.
- **contacts**, **campaigns** (spent, revenue, converted_count), **landing_pages** (views, conversions).

### Analítica (`app/models/analytics.py`)
- **analytics_snapshots**: métricas pre-agregadas por día (orders, revenue, affiliate_conversions, payments_confirmed/failed, volumen, etc.).
- **reports**, **funnels**, **funnel_steps**.

### Otros (autenticación, conversaciones, automatización, auditoría)
- **users**, **workspaces**, **api_keys** (auth/multi-tenant).
- **conversations**, **messages**, **chatbots**.
- **workflows** (automatizaciones: status, last_executed_at, total/successful executions).
- **audit_logs**.

### Nota importante
`offer.py` (Offer, Conversion) **no está exportado** en `app/models/__init__.py`, aunque el servicio `offer_service` lo importa directamente y funciona. No se crea tabla duplicada.

## 3. ENDPOINTS DEL BACKEND

### Montados (antes de esta fase)
| Prefijo | Endpoints relevantes para el dashboard |
|---------|----------------------------------------|
| `/auth` | login, register, me (JWT requerido en todos los datos) |
| `/sales` | leads, contacts, campaigns, landing-pages |
| `/offers` | ofertas, conversiones (listar/crear/verificar) |
| `/market` | nichos, productos, redes de afiliados |
| `/products` | productos (legado) |
| `/workflows`, `/agents`, `/approvals`, `/webhooks`, `/conversations`, `/users`, `/workspaces`, `/health` | automatización, agentes, webhooks, usuarios |

### NO montados (antes de esta fase) — montados en NEXUS-DB-UI
| Prefijo | Endpoints relevantes | Estado tras la fase |
|---------|--------------------|---------------------|
| `/payments` | `POST/GET /cobros`, `GET /cobros/{reference}`, `GET /transactions`, `GET /webhooks`, `GET /reconciliations` | ✅ Montado |
| `/analytics` | `GET /dashboard/summary` (métricas reales de DB), snapshots, reportes, embudos | ✅ Montado |

### Endpoint clave para el dashboard
`GET /analytics/dashboard/summary?range=7d\|30d\|90d\|this_quarter` — consulta **real sobre tablas** y devuelve kpis, campaigns, affiliate_products, automations, recent_activity, integrations, payments, conversions, products, orders, date_range.

Requisito: JWT válido (`/auth/login`). Sin token → 401.

## 4. DATOS EXISTENTES vs. INDICADORES DEL TABLERO

| Indicador del tablero | Fuente real (tabla) | ¿Está persistido? |
|-----------------------|---------------------|-------------------|
| Total de pedidos | `transactions` (origen=DIRECT_SALE) | ✅ Sí |
| Ventas confirmadas | `transactions` (DIRECT_SALE + CONFIRMED) | ✅ Sí |
| Importe de transacciones | `transactions` (sum amount) | ✅ Sí |
| Pagos pendientes | `transactions` (status=PENDING) | ✅ Sí |
| Pagos confirmados | `transactions` (status=CONFIRMED) | ✅ Sí |
| Pagos fallidos | `transactions` (status=FAILED) | ✅ Sí |
| Solicitudes CoDi Push | `transactions` (payment_method=codi_push) | ✅ Sí |
| Payment Links generados | `transactions` (payment_method=payment_link) | ✅ Sí |
| Productos registrados | `products` (count) | ✅ Sí |
| Productos afiliados | `products` (todos tienen affiliate_url) | ✅ Sí |
| Conversiones registradas | `conversions` (count) | ✅ Sí |
| Actividad reciente | `transactions` (últimas 10) | ✅ Sí |
| Rendimiento comercial | `campaigns` (spent, revenue, roas) | ✅ Sí |
| Historial de operaciones | `transactions` (listado paginado) | ✅ Sí |

## 5. DATOS QUE NO EXISTEN AÚN (no se inventan)

- **No hay tabla `orders`** separada: las transacciones (`transactions`) funcionan como pedidos/órdenes de pago.
- **No hay tabla de "insights" persistida**: la inteligencia de agente no se almacena; no hay datos reales de insights para mostrar.
- **No hay comparativas periodo-vs-periodo almacenadas**: se calculan sobre la consulta actual (no hay histórico precargado).
- **No hay feed en tiempo real de precios/comisiones** más allá de lo guardado en `products`.

## 6. PROBLEMAS PREEXISTENTES ENCONTRADOS (no introducidos en esta fase)

1. **Endpoints `/payments` y `/analytics` no estaban montados** en `app/api/v1/router.py` → `/dashboard/summary`, `/payments/transactions`, etc. no estaban disponibles. → **Corregido en esta fase.**
2. **`analytics.py` usaba `settings` sin importarlo** (`settings.PEY_API_KEY`, `settings.AWIN_API_TOKEN`) → NameError en tiempo de ejecución al invocar `/dashboard/summary`. → **Corregido.**
3. **`payments.py` usaba `datetime`/`timedelta`/`timezone` sin importarlos** → NameError al crear un cobro o consultar su estado. → **Corregido.**
4. **Relación `Reconciliation.internal_transaction`**: `transactions.reconciliation_id → reconciliations.id` y `reconciliations.internal_transaction_id → transactions.id` crean múltiples caminos de clave foránea entre las mismas tablas; SQLAlchemy no puede determinar la condición de unión al configurar los mappers. Esto impide el arranque limpio / registro de nuevos usuarios en el servidor en ejecución. → **Preexistente, documentado como limitación (ver DATOS_NO_DISPONIBLES.md).** No se modificó el modelo para evitar refactorización ajena al objetivo.
5. **Pruebas de backend no ejecutables en este entorno**: `pytest-asyncio` no estaba instalado y `asyncio.get_event_loop()` fue eliminado en Python 3.14 → las pruebas async fallan por el entorno, no por el código. → Documentado.

## 7. CONCLUSIÓN DE AUDITORÍA

Todos los indicadores del tablero tienen soporte de persistencia real en tablas existentes. No se requieren tablas nuevas. Los únicos huecos son insights (no persistidos) y comparativas históricas (no almacenadas), que se reportan como no disponibles en lugar de inventarse.
