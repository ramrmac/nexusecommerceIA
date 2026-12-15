# Módulo de Descubrimiento de Productos - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Permitir registrar, clasificar y evaluar productos para su potencial comercial. Cada producto debe tener datos claros y verificables, sin inventar precios, enlaces, comerciantes ni comisiones.

## 1.1 Esquema del Producto

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre` | String | Nombre del producto | ✅ |
| `descripcion` | Text | Descripción del producto | ✅ |
| `categoria` | String | Categoría principal | ✅ |
| `subcategoria` | String | Subcategoría opcional | ⚪ **Pendiente** |
| `nicho` | UUID | Referencia al nicho comercial | ✅ |
| `comerciante` | String | Nombre del comerciante o empresa | ⚪ **Pendiente** |
| `precio` | Float | Precio en la moneda del producto | ⚪ **Pendiente** |
| `moneda` | String | Código ISO de moneda (ej. 'MXN', 'USD') | ⚪ **Pendiente** |
| `comision` | Float | Porcentaje de comisión anunciado | ⚠️ **Anunciado (no confirmado)** |
| `tipo_comision` | String | 'percentage', 'fixed', 'hybrid' | ⚪ **Pendiente** |
| `programa_asociado` | UUID | Referencia al programa de afiliados | ⚪ **Pendiente** |
| `url_origen` | String | URL de donde se obtuvo el producto | ⚪ **Pendiente** |
| `estado_disponibilidad` | String | 'available', 'out_of_stock', 'pre_order' | ⚪ **Pendiente** |
| `fecha_verificacion` | Date | Cuándo se verificó el producto | ⚪ **Pendiente** |
| `evidencias` | JSON | Capturas, enlaces, documentación | ⚪ **Pendiente** |
| `estado_revision` | String | 'pending', 'approved', 'rejected' | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca producto de demo | ✅ |

**Reglas críticas:**
- `precio` y `moneda` o los dos están completos o los dos son `NULL`. No registres un precio sin moneda.
- `comision` es el porcentaje anunciado por el programa, **nunca** es el ingreso real confirmado.
- `is_demo` debe ser `True` cuando los datos sean de demostración y `False` cuando provengan de fuentes verificables.
- `fecha_verificacion` debe ser reciente (máximo 30 días) para productos que no sean `is_demo`.

### 1.2 Clasificación de Productos

| Atributo | Valores | Descripción |
|---------|---------|-------------|
| `categoria` | Cualquier string | Libre, pero debe ser consistente |
| `tipo_comision` | 'percentage', 'fixed', 'hybrid' | Cómo se calcula la comisión |
| `estado_disponibilidad` | 'available', 'out_of_stock', 'pre_order' | Estado actual del producto |

**Regla de consistencia:** Si `tipo_comision = 'fixed'`, entonces `comision` debe ser un número fijo (no un porcentaje). Si `tipo_comision = 'percentage'`, `comision` debe ser un valor entre 0 y 100.

## 2. Registro de Productos

| Campo | Tipo | Descripción | Verificación |
|-------|------|-------------|--------------|
| `id` | UUID | Identificador único | ✅ |
| `nombre_producto` | String | Nombre del producto tal como aparece | ✅ |
| `descripcion` | Text | Descripción completa | ✅ |
| `categoria` | String | Categoría principal | ✅ |
| `nicho` | UUID | FK a mercado_nicho | ✅ |
| `comerciante` | String | Nombre de la empresa o vendedor | ⚪ **Pendiente** |
| `precio` | Float | Precio en la moneda del producto | ⚪ **Pendiente** |
| `moneda` | String | Código ISO (ej. 'MXN', 'USD') | ⚪ **Pendiente** |
| `comision` | Float | Porcentaje anunciado (0-100) | ⚠️ **Anunciado** |
| `tipo_comision` | String | 'percentage', 'fixed', 'hybrid' | ⚠️ **Definir** |
| `programa_asociado` | UUID | FK a affiliate_programs | ⚪ **Pendiente** |
| `url_origen` | String | URL de la página del producto | ⚪ **Pendiente** |
| `estado_disponibilidad` | String | 'available', 'out_of_stock', 'pre_order' | ⚪ **Pendiente** |
| `fecha_verificacion` | Date | Cuándo se verificó | ⚪ **Pendiente** |
| `evidencias` | JSON | Lista con capturas, enlaces, docs | ⚪ **Pendiente** |
| `ultima_actualizacion` | Date | Cuando se actualizó el registro | ⚪ **Pendiente** |
| `is_demo` | Boolean | Marca producto de demo | ✅ |

**Regla crítica:** Si `is_demo = False` y `comerciante`, `precio`, `moneda` o `url_origen` están `NULL`, el registro está incompleto y debe marcarse como `is_demo = True`.

## 3. Comparación de Productos

Permitir comparar productos dentro de un nicho.

| Campo | Descripción |
|-------|-----------|
| `producto_a` | UUID | Referencia al primer producto |
| `producto_b` | UUID | Referencia al segundo producto |
| `criteria` | JSON | Criterios de comparación (precio, comisión, categoría, etc.) |
| `resultado` | JSON | Resultados de la comparación |
| `fecha_comparacion` | Date | Cuándo se realizó la comparación |

**Ejemplo de `criteria`:**
```json
{"precio": True, "comision": True, "categoria": True, "disponibilidad": True}
```

**Ejemplo de `resultado`:**
```json
{"precio": "Producto A es 20% más barato", "comision": "Producto B ofrece 5% más de comisión", "ganador": "Producto A"}
```

## 3. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/products` | GET | Listar productos con filtros | Demo / Auth |
| `/api/v1/products` | POST | Registrar nuevo producto | Demo / Auth |
| `/api/v1/products/{product_id}` | GET | Obtener producto por ID | Demo / Auth |
| `/api/v1/products/{product_id}` | PUT | Actualizar producto | Demo / Auth |
| `/api/v1/products/compare` | POST | Comparar dos productos | Demo / Auth |

## 4. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `precio IS NULL XOR moneda IS NULL` | Siempre | O ambos están completos o ambos son NULL |
| `comision < 0 O comision > 100` | Siempre | Comisión debe estar en rango 0-100 |
| `tipo_comision = 'fixed' XOR comision ES NUMERICO ENTRE 0 Y 100` | Siempre | Fixed vs percentage validation |
| `is_demo = False XOR (comerciante IS NOT NULL AND precio IS NOT NULL AND moneda IS NOT NULL AND url_origen IS NOT NULL)` | Siempre | Productos reales deben tener todos los datos |

## 4. Estados de Producto

| Estado | Significado | Cuándo Aplicar |
|--------|-------------|----------------|
| `borrador` | Producto en definición | Trabajo diario |
| `revision` | En revisión (pending data) | Faltan datos críticos |
| `aprobado` | Datos completos y verificables | Listo para ofertas |
| `archivado` | Sin acción futura | Datos obsoletos o errores |

## 5. Próximos Pasos NEXUS-003

1. Implementar módulo `affiliate_networks` y `affiliate_programs`
2. Crear endpoints API para productos con validaciones completas
3. Integrar con el módulo de inteligencia de mercado (enlazar `nicho` → `producto`)
4. Implementar módulo de rentabilidad y ofertas
5. Integrar con el frontend existente

---
**Módulo de Descubrimiento de Productos NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Entidades implementadas:** Producto con esquema completo + reglas de negocio  
**Pending:** Datos reales, integración API, integración frontend
