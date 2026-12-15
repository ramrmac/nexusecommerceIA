# Módulo de Seguimiento y Atribución - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Implementar una base de tracking para registrar eventos comerciales cuando corresponda. Differenciar claramente entre circuito de afiliados y circuito de comercio directo.

No afirmes que Nexus recibe el pago del comprador. No afirmes que la comisión está liquidada sin confirmación.

## 1. Tipos de Eventos

### 1.1 Eventos de Afiliación

| Evento | Descripción | Cuándo Registrarse |
|---------|-------------|-------------------|
| `clic` | Usuario hizo clic en un enlace afiliado | Cuando el usuario hace clic |
| `visita` | Usuario llegó a la página del comerciante | Cuando el usuario llega al dominio del comerciante |
| `lead` | Usuario completó un formulario de lead | Cuando el usuario sube un formulario |
| `compra_reportada` | El comerciante reportó una venta | Cuando el comerciante reporte una venta |
| `cancelacion` | El comprador canceló una compra | Cuando se registra un cancelamiento |
| `reembolso_reportado` | Se reportó un reembolso | Cuando se reporta un reembolso |

**Regla crítica:** `compra_reportada` NO significa que Nexus haya recibido el pago del comprador. Solo indica que el comerciante reportó una venta.

### 1.2 Eventos de Comercio Directo

| Evento | Descripción | Cuándo Registrarse |
|---------|-------------|-------------------|
| `compra` | El comprador completó una compra propia | Cuando el comprador termina el checkout |
| `reembolso` | Se emitió un reembolso | Cuando se emite un reembolso |
| `reembolso_reportado` | Se reportó un reembolso | Cuando se reporta un reembolso |

**Regla crítica:** El circuito de comercio directo debe permanecer independiente y separado del circuito de afiliados.

## 2. Campos por Evento

| Campo | Tipo | Evento Afiliación | Evento Comercio Directo |
|---------|------|-------------------|----------------------|
| `id` | UUID | ✅ | ✅ |
| `funnel_id` | UUID | ✅ (opcional) | ✅ (opcional) |
| `campana_id` | UUID | ✅ (opcional) | ✅ (opcional) |
| `producto_id` | UUID | ✅ (opcional) | ✅ (opcional) |
| `oferta_id` | UUID | ✅ (opcional) | ✅ (opcional) |
| `canal_origen` | String | ✅ 'afiliado', 'propio', 'social', 'buscador' | ✅ 'propio', 'directo' |
| `fecha_evento` | Date | ✅ | ✅ |
| `fecha_procesamiento` | Date | ⚪ **Pendiente** | ⚪ **Pendiente** |
| `origen_id` | UUID | Identificador de sesión o atribución | ✅ (sesión Affiliate) | ✅ (sesión Directo) |
| `origen_fuente` | String | Nombre de la fuente (ej. 'Google', 'Facebook') | ✅ | ✅ |
| `monto` | Float | ⚪ **Pendiente** (solo comercio directo) | ✅ (solo si es compra) |
| `moneda` | String | ⚪ **Pendiente** (solo comercio directo) | ✅ (solo comercio directo) |
| `es_demo` | Boolean | ✅ | ✅ |

**Regla crítica:** `monto` y `moneda` sólo deben registrarse para eventos de `comercio directo` (compra, reembolso). Para eventos de afiliación, estos campos deben ser `NULL`.

## 2. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/tracking` | POST | Registrar nuevo evento | Demo / Auth |
| `/api/v1/tracking/history` | GET | Obtener historial de eventos | Demo / Auth |

## 3. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `evento IN ('clic', 'visita', 'lead', 'compra_reportada', 'cancelacion', 'reembolso_reportado', 'compra', 'reembolso')` | Siempre | Evento debe ser uno de los definidos |
| `canal_origen IN ('afiliado', 'propio', 'social', 'buscador', 'directo')` | Siempre | Canal debe ser uno de los definidos |
| `monto IS NULL XOR evento IN ('clic', 'visita', 'lead')` | Siempre | Monto NULL para eventos de afiliación |
| `monto IS NOT NULL XOR evento IN ('compra', 'reembolso')` | Siempre | Monto NOT NULL para eventos de comercio directo |
| `es_demo IS NOT NULL` | Siempre | es_demo debe estar definido |

## 3. Próximos Pasos NEXUS-003

1. Implementar control de consumo para evitar registros duplicados de clics
2. Crear endpoints API completos para tracking
3. Integrar con el módulo de funnels (asociar eventos a funnels)
4. Integrar con el frontend existente
5. Definir criterios de conversión reportada vs. verificada

---
**Módulo de Seguimiento y Atribución NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Eventos implementados:** 6 eventos (3 afiliación, 3 comercio directo)  
**Campos implementados:** id, fecha, canal_origen, es_demo  
**Pending:** Datos reales, integración API, integración frontend
