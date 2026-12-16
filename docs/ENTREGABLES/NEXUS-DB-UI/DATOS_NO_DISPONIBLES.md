# DATOS NO DISPONIBLES Y LIMITACIONES — NEXUS-DB-UI

**Fecha:** 2026-12-15  
**Propósito:** documentar qué indicadores NO tienen soporte de persistencia todavía, qué requiere desarrollo adicional y qué problemas preexistentes bloquean parcialmente la integración. Nada se inventa para completar indicadores faltantes.

## 1. INDICADORES CONECTADOS (datos reales de la BD)

Todos los indicadores listados en el requisito 2 del encargo están conectados a consultas reales sobre tablas existentes:

- Total de pedidos, ventas confirmadas, importe de transacciones, pagos pendientes/confirmados/fallidos, solicitudes CoDi Push, Payment Links generados, productos registrados, productos afiliados, conversiones registradas, actividad reciente, rendimiento comercial, historial de operaciones.

## 2. INDICADORES NO DISPONIBLES (no hay tabla que los almacene)

| Indicador | ¿Por qué no disponible? | Qué se muestra en su lugar |
|-----------|------------------------|----------------------------|
| Insights del tablero (Nexus AI Insights) | No existe tabla de insights ni persistencia de inteligencia de agente. | `insights: []` (lista vacía). No se inventan insights. |
| Comparativas periodo-vs-periodo (porcentajes de variación reales) | No hay histórico almacenado de métricas agregadas por periodo. | `trend: "neutral"`, `trend_value: null`. No se inventan porcentajes. |
| Datos en tiempo real por WebSocket/push | No hay canal de tiempo real implementado. | Refresco manual y consulta inicial; los indicadores se actualizan al recargar o al cambiar el filtro de período. |

## 3. DESARROLLO ADICIONAL REQUERIDO

| Elemento | Qué se necesita | Prioridad para el tablero |
|----------|-----------------|---------------------------|
| Tabla de insights / inteligencia de agente | Almacenar y consultar insights generados por agentes para mostrarlos en el tablero. | Media (el tablero funciona sin ellos, vacíos). |
| Histórico de métricas para comparativas | Tabla de snapshots ya existe (`analytics_snapshots`) pero no se alimenta automáticamente; calcular comparativas reales requiere poblarla. | Media. |
| Canal de tiempo real | WebSocket o polling para actualizar indicadores sin recargar. | Baja (se cumple con consulta manual y cambio de filtro). |
| Detalle de transacción por ID | Alinear la ruta del backend (`/payments/cobros/{reference}`) con la que consume el frontend (`/payments/transactions/{id}`). | Baja (afecta solo el detalle, no el tablero principal). |

## 4. PROBLEMAS PREEXISTENTES (no introducidos en esta fase)

### 4.1 Relación `Reconciliation` en el modelo de pagos
`transactions.reconciliation_id → reconciliations.id` y `reconciliations.internal_transaction_id → transactions.id` crean múltiples caminos de clave foránea entre las mismas tablas. SQLAlchemy no puede determinar la condición de unión al configurar los mappers (`relationship Reconciliation.internal_transaction`).

**Efecto:** el servidor en ejecución (uvicorn) falla al configurar los mappers al arrancar, lo que afecta el registro de nuevos usuarios (`POST /auth/register`).

**Efecto en el tablero:** ninguno directo. El endpoint `/analytics/dashboard/summary` y los de pagos/transacciones no dependen de `Reconciliation` y funcionan correctamente una vez el usuario autenticado existe.

**Acción:** no se modificó el modelo (regla: no modificar modelos sin justificación y evitar refactorización ajena al objetivo). Queda pendiente para una fase dedicada al modelo de pagos.

### 4.2 Endpoints no montados (ya corregidos)
`/payments` y `/analytics` no estaban montados en `router.py`. Se montaron en esta fase.

### 4.3 Importes faltantes (ya corregidos)
- `analytics.py` usaba `settings` sin importarlo.
- `payments.py` usaba `datetime`/`timedelta`/`timezone` sin importarlos.

### 4.4 Entorno de pruebas no ejecutable
`pytest-asyncio` no instalado y `asyncio.get_event_loop()` eliminado en Python 3.14. El suite oficial de backend no se ejecuta en este entorno.

## 5. ESTADO DE DATOS DE DEMOSTRACIÓN

- `mockData.ts` se conserva en el repositorio pero **ya no es fuente del tablero**.
- El dashboard consume exclusivamente `GET /analytics/dashboard/summary` (datos reales de la BD).
- `isDemo: false` en todos los indicadores entregados al frontend.
- No hay arrays de demostración ni cifras estáticas presentadas como reales.

## 6. CRITERIO DE CIERRE

El tablero muestra exclusivamente datos obtenidos de la base de datos mediante el backend. Los indicadores sin soporte de persistencia se reportan vacíos o neutros, nunca inventados.

**Estado de cierre:** `INTEGRACIÓN_PARCIAL` — todos los indicadores con soporte de persistencia están conectados; faltan insights, comparativas históricas y tiempo real, documentados arriba; y el registro de nuevos usuarios está bloqueado por el error preexistente de `Reconciliation` (el flujo de datos del tablero para un usuario ya autenticado funciona).
