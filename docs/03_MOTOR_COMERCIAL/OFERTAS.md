# Módulo de Ofertas Comerciales - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Implementar la creación y administración de ofertas comerciales. Una oferta representa una presentación comercial de un producto con una propuesta de valor específica.

No inventes descuentos, promociones ni beneficios que el comerciante no haya confirmado.

## 1. Estructura de una Oferta

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `producto_id` | UUID | Referencia al producto | ✅ |
| `titulo` | String | Título de la oferta | ✅ |
| `subtitulo` | String | Subtítulo descriptivo | ⚪ **Pendiente** |
| `propuesta_valor` | Text | Texto principal de la propuesta | ⚪ **Pendiente** |
| `publico_objetivo` | Text | Descripción del público objetivo | ⚪ **Pendiente** |
| `beneficios` | JSON | Lista de beneficios enumerados | ⚪ **Pendiente** |
| `argumentos_comerciales` | Text | Argumentos de venta | ⚪ **Pendiente** |
| `precio_referencia` | Float | Precio de referencia (mayor MSRP) | ⚪ **Pendiente** |
| `precio_oferta` | Float | Precio ofertado (si hay descuento) | ⚪ **Pendiente** |
| `descuento_porcentaje` | Float | Descuento aplicado (%) | ⚠️ **Sólo si hay descuento real** |
| `comision_esperada` | Float | Comisión esperada (%) | ⚠️ **Sólo comisión anunciada** |
| `condiciones` | Text | Condiciones y términos | ⚪ **Pendiente** |
| `llamada_accion` | Texto | CTA (ej. "Comprar ahora", "Obtener oferta") | ⚪ **Pendiente** |
| `landing_page_id` | UUID | FK a landing_pages (pending) | ⚪ **Pendiente** |
| `campaña_id` | UUID | FK a campaigns (pending) | ⚪ **Pendiente** |
| `estado` | String | 'borrador', 'en_revision', 'aprobada', 'publicada', 'pausada', 'archivada' | ✅ |
| `fecha_publicacion` | Date | Cuándo se publicó | ⚪ **Pendiente** |
| `fecha_expiracion` | Date | Cuándo expira la oferta | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca oferta de demo | ✅ |

**Reglas críticas:**
- Si `precio_oferta` está completo, entonces `descuento_porcentaje` debe calcularse como:
  `(precio_referencia - precio_oferta) / precio_referencia * 100`
- Si no hay descuento real, `descuento_porcentaje` debe ser `NULL` y `precio_oferta` debe ser `NULL`.
- `comision_esperada` es la comisión anunciada por el programa, **nunca** el ingreso real confirmado.
- Si `is_demo = True`, entonces todos los campos opcionales pueden ser `NULL`.

### 1.2 Estados de Oferta

| Estado | Significado | Cuándo Aplicar |
|--------|-------------|----------------|
| `borrador` | Oferta en definición | Trabajo diario |
| `en_revision` | Revisión por equipo | Requiere aprobación |
| `aprobada` | Aprobada para publicar | Lista para publicar |
| `publicada` | Publicada activamente | En curso |
| `pausada` | Actividad temporalmente paralizada | Pausa estratégica |
| `archivada` | Archivada definitivamente | Sin acción futura |

## 2. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/offers` | GET | Listar ofertas | Demo / Auth |
| `/api/v1/offers` | POST | Crear nueva oferta | Demo / Auth |
| `/api/v1/offers/{offer_id}` | GET | Obtener oferta por ID | Demo / Auth |
| `/api/v1/offers/{offer_id}` | PUT | Actualizar oferta | Demo / Auth |
| `/api/v1/offers/{offer_id}` | DELETE | Archivar oferta (cambiar estado a 'archivada') | Demo / Auth |

## 3. Regla de Transición de Estados

| De → Hasta | Viable | Comentario |
|------------|--------|------------|
| `borrador` → `en_revision` | ✅ | Equipo de revisión aprobado |
| `borrador` → `archivado` | ✅ | Decisión de no continuar |
| `en_revision` → `aprobada` | ✅ | Revisión exitosa |
| `en_revision` → `borrador` | ✅ | Revisión denegada |
| `aprobada` → `pausada` | ✅ | Pausa estratégica |
| `pausada` → `aprobada` | ✅ | Reactivación |
| `cualquier` → `archivado` | ✅ | Estado final, sin retorno |

## 5. Próximos Pasos NEXUS-003

1. Implementar módulo de campañas (enlazar ofertas → campañas)
2. Crear endpoints API completos para ofertas
3. Integrar con el módulo de product discovery (enlazar producto → oferta)
4. Implementar módulo de campañas comerciales
5. Integrar con el frontend existente

---
**Módulo de Ofertas Comerciales NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Estructura implementada:** Campos completos, estados, reglas de negocio, API endpoints  
**Pending:** Datos reales, integración API, integración frontend
