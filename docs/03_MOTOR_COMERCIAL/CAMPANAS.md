# Módulo de Campañas Comerciales - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Implementar la administración de campañas comerciales. Cada campaña debe poder existir en estado de planificación sin necesidad de publicar anuncios en plataformas externas.

No conectes plataformas publicitarias ni gaste presupuesto automáticamente.

Las campañas deben poder existir en estado de planificación sin necesidad de publicar anuncios.

## 1. Estructura de una Campaña

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre de la campaña | ✅ |
| `objetivo` | String | 'conversiones', 'clics', 'reconocimiento' | ✅ |
| `nicho_id` | UUID | FK a mercado_nicho | ✅ |
| `oferta_id` | UUID | FK a ofertas | ⚪ **Pendiente** |
| `publico_objetivo` | Text | Descripción del público objetivo | ⚪ **Pendiente** |
| `canal` | String | 'afiliado', 'propio', 'social', 'buscador' | ⚪ **Pendiente** |
| `presupuesto_planificado` | Float | Prespuesto en moneda local | ⚪ **Pendiente** |
| `periodo_inicio` | Date | Fecha de inicio | ⚪ **Pendiente** |
| `periodo_fin` | Date | Fecha de fin | ⚪ **Pendiente** |
| `indicadores` | JSON | KPIs a seguir (clics, conversiones, etc.) | ⚪ **Pendiente** |
| `resultados` | JSON | KPIs reales conseguidos | ⚪ **Pendiente** |
| `estado` | String | 'borrador', 'planificacion', 'activa', 'pausada', 'archivada' | ✅ |
| `fecha_creacion` | Date | Cuándo se creó | ✅ |
| `fecha_ultima_actualizacion` | Date | Cuándo se actualizó por última vez | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca campaña de demo | ✅ |

**Regla de estado:**
- `presupuesto_planificado` debe ser `NULL` cuando `estado = 'borrador'` o `estado = 'planificacion'`.
- `periodo_inicio` y `periodo_fin` deben estar completos cuando `estado = 'activa'`.
- Si `is_demo = True`, los campos opcionales pueden ser `NULL`.

## 2. Tipos de Campaña

| Tipo | Descripción | Caso de Uso |
|---------|-------------|-------------|
| `afiliado` | Campaña de afiliado que dirige al comerciante | Promover productos de terceros |
| `propio` | Campaña propia de Nexus para sus productos | Promover productos propios (si los hay) |
| `social` | Campaña en redes sociales (Facebook, Instagram, etc.) | Tráfico desde plataformas sociales |
| `buscador` | Campaña en buscadores (Google Ads, Bing Ads) | Tráfico desde búsquedas |

## 3. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/campaigns` | GET | Listar campañas | Demo / Auth |
| `/api/v1/campaigns` | POST | Crear nueva campaña | Demo / Auth |
| `/api/v1/campaigns/{campaign_id}` | GET | Obtener campaña por ID | Demo / Auth |
| `/api/v1/campaigns/{campaign_id}` | PUT | Actualizar campaña | Demo / Auth |
| `/api/v1/campaigns/{campaign_id}` | DELETE | Archivar campaña (cambiar estado a 'archivada') | Demo / Auth |

## 3. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `estado = 'activa' XOR (presupuesto_planificado IS NOT NULL XOR periodo_inicio IS NOT NULL XOR periodo_fin IS NOT NULL)` | Siempre | Una campaña activa requiere recursos planificados |
| `canal = 'afiliado' XOR oferta_id IS NOT NULL` | Siempre | Campaña afiliada requiere oferta |
| `canal IN ('social', 'buscador') XOR presupuesto_planificado IS NOT NULL` | Siempre | Campañas de pago requieren presupuesto |
| `fecha_fin < fecha_inicio` | Nunca | La fecha de fin no puede ser anterior a la de inicio |

## 3. Estados de Campaña

| Estado | Significado | Cuándo Aplicar |
|----------|-------------|----------------|
| `borrador` | Campaña en definición | Trabajo diario |
| `planificacion` | Campaña planificada, sin publicación | Preparación |
| `activa` | Campaña activa | Publicada y con recursos |
| `pausada` | Campaña pausada | Recursos pausados |
| `archivada` | Campaña archivada | Sin acción futura |

## 3. Integración con Ofertas

| Relación | Descripción |
|----------|-------------|
| `campana.oferta_id → oferta.id` | Una campaña puede estar vinculada a una oferta |
| `campana.oferta_id IS NULL` | Campaña sin oferta específica (promoción general) |
| Una oferta puede estar asociada a múltiples campañas (N:M) | A través de tabla de unión |

## 5. Próximos Pasos NEXUS-003

1. Implementar módulo de tracking y atribución
2. Crear endpoints API completos para campañas
3. Integrar con el módulo ofertas (enlazar campaña → oferta)
4. Integrar con el frontend existente
5. Implementar módulo de funnels y tracking de conversión

---
**Módulo de Campañas Comerciales NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Estructura implementada:** Campos completos, estados, tipos de campaña, API endpoints, validaciones, estados de campaña  
**Pending:** Datos reales, integración API, integración frontend
