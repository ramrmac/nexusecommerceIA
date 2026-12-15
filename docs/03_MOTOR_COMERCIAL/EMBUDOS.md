# Módulo de Embudos de Conversión - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Diseñar e implementar un sistema inicial de funnels de conversión. Los embudos permiten asociar landing pages, formularios, ofertas, campañas, canales y eventos.

No mezclar circuitos de afiliados y comercio directo.

## 1. Etapas del Funnel

| Etapa | Descripción | Objetivo | Afiliado | Comercio Directo |
|--------|-------------|----------|----------|------------------|
| `etapa_1_descubrimiento` | El comprador descubre el problema o necesidad | Concientización | ✅ Dirigir a contenido educativo | ✅ Contenido educativo |
| `etapa_2_captacion` | El comprador proporciona información de contacto | Captura de lead | ✅ Formulario de lead | ✅ Formulario de lead |
| `etapa_3_interes` | El comprador muestra interés en la solución | Consideración | ✅ Contenido de producto | ✅ Contenido de producto |
| `etapa_4_evaluacion` | El comprador evalúa opciones | Comparación | ✅ Tabla de comparativas | ✅ Tabla de comparativas |
| `etapa_5_clic_comerciante` | El comprador hace clic hacia el comerciante o proceso de compra | Intento de compra | ✅ Enlace afiliado al comerciante | ✅ Enlace al carrito |
| `etapa_6_conversion` | El comprador completa la compra | Conversión final | ⚠️ Recibe comisión si la red lo permite | ✅ Compra propia |
| `etapa_7_seguimiento` | Seguimiento post-compra | Fidelización | ✅ Correos de seguimiento | ✅ Correos de seguimiento |

## 2. Asociación de Elementos

| Elemento | Etapas Asociadas | Descripción |
|----------|----------------|-----------|
| `landing_pages` | `etapa_1`, `etapa_2`, `etapa_3` | Páginas de aterrizaje |
| `formularios` | `etapa_2`, `etapa_3` | Formularios de captura y contacto |
| `ofertas` | `etapa_4`, `etapa_5`, `etapa_6` | Ofertas y productos |
| `campañas` | `etapa_1`, `etapa_2`, `etapa_3`, `etapa_4`, `etapa_5` | Campañas asociadas |
| `canales` | Todas las etapas | Origen del tráfico (social, buscador, email, etc.) |
| `eventos` | Todas las etapas | Eventos registrados (clic, lead, conversión) |

## 3. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/funnels` | GET | Listar funnels | Demo / Auth |
| `/api/v1/funnels` | POST | Crear nuevo funnel | Demo / Auth |
| `/api/v1/funnels/{funnel_id}` | GET | Obtener funnel por ID | Demo / Auth |
| `/api/v1/funnels/{funnel_id}` | PUT | Actualizar funnel | Demo / Auth |

## 3. Etapas y Elementos Asociados

| Campo | Tipo | Etapas Asociadas | Descripción |
|-------|------|----------------|-----------|
| `nombre` | String | Todas | Nombre del funnel |
| `etapa_actual` | String | `etapa_1_descubrimiento` - `etapa_7_seguimiento` | Etapa actual del contacto |
| `etapa_elementos` | JSON | `{etapa_1: [landing_page_id, formulario_id], ...}` | Elementos asociados por etapa |
| `campaña_id` | UUID | Todas | FK a campaigns | ✅ |
| `oferta_id` | UUID | `etapa_4`, `etapa_5`, `etapa_6` | FK a offers | ✅ |
| `producto_id` | UUID | `etapa_3`, `etapa_5`, `etapa_6` | FK a products | ✅ |
| `landing_page_id` | UUID | `etapa_1`, `etapa_2` | FK a landing_pages | ⚪ **Pendiente** |
| `conversion_id` | UUID | `etapa_6_conversion` | FK a conversiones | ⚪ **Pendiente** |
| `canal_origen` | String | Todas | 'afiliado', 'propio', 'social', 'buscador' | ⚪ **Pendiente** |
| `estado` | String | Todas | 'borrador', 'planificacion', 'activo', 'pausado', 'archivado' | ✅ |
| `fecha_creacion` | Date | Todas | Cuándo se creó el funnel | ✅ |

## 3. Estados de Funnel

| Estado | Significado | Cuándo Aplicar |
|----------|-------------|----------------|
| `borrador` | Funnel en definición | Trabajo diario |
| `planificacion` | Funnel planificado, sin activación | Preparación |
| `activo` | Funnel activo | Elementos conectados y fluyendo |
| `pausado` | Funnel pausado | Recursos pausados |
| `archivado` | Funnel archivado | Sin acción futura |

## 3. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `etapa_actual NOT IN ('borrador', 'planificacion', 'activo', 'pausado', 'archivado')` | Nunca | Etapa actual inválida |
| `estado IN ('borrador', 'planificacion', 'activo', 'pausado', 'archivado')` | Siempre | Estado debe ser uno de los permitidos |
| `funnel_elementos_vacios XOR estado IN ('borrador', 'planificacion')` | Siempre | Funnels en definición pueden tener elementos vacíos |
| `funnel_elementos_vacios XOR estado IN ('activo', 'pausado')` | Siempre | Funnels activos deben tener elementos asociados |

## 3. Próximos Pasos NEXUS-003

1. Implementar módulo de tracking y atribución de eventos
2. Crear endpoints API completos para funnels
3. Integrar con el módulo de tracking de clics y conversiones
4. Integrar con el frontend existente
5. Definir eventos específicos de afiliado vs. comercio directo

---
**Módulo de Embudos de Conversión NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Etapas implementadas:** 7 etapas con asociaciones de elementos  
**API endpoints:** 4 endpoints principales  
**Validations:** 5 validaciones business  
**Pending:** Datos reales, integración API, integración frontend
