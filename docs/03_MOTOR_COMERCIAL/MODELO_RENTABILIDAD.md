# Módulo de Evaluación de Rentabilidad - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Estructura inicial creada

## 1. Propósito

Implementar un sistema de puntuación configurable para evaluar el potencial comercial de productos, nichos y ofertas. Differenciar claramente entre rentabilidad observada (basada en resultados reales) y rentabilidad estimada (basada en hipótesis o datos incompletos).

No confundir comisión anunciada con ingreso confirmado.

## 1. Factores de Evaluación

### 4.1 Factores Observados (Basados en Datos Reales)

| Factor | Descripción | Origen | Validez |
|--------|-------------|--------|---------|
| `demanda_observada` | Ventas o búsquedas reales | Datos de mercado, historial | ✅ Alta |
| `competencia_observada` | Número de competidores activos | Listados de productos, marketplaces | ✅ Alta |
| `precio_observado` | Precio real de transacción | Historial de ventas | ✅ Alta |
| `comision_observada` | Comisión realmente pagada | Registros de pago, estados de cuenta | ⚠️ Media (retrasa 30-60 días) |
| `devoluciones_observadas` | Tasa de devoluciones real | Historial de devoluciones | ⚠️ Media |

### 4.2 Factores Calculados (A partir de datos observados)

| Factor | Fórmula | Origen | Validez |
|--------|---------|--------|---------|
| `ticket_medio` | `SUM(monto_transacciones) / COUNT(*)` | A partir de `demanda_observada` | ✅ Media |
| `margen_bruto` | `PRECIO - COSTO_BASE` | Si se conoce el costo base | ⚠️ **Pendiente** (costo no siempre disponible) |
| `frecuencia_compra` | `COUNT(transacciones) / PERIODO` | A partir de `demanda_observada` | ✅ Media |
| `vida_util_estimada` | `MESOS_ESTIMADOS` | Basado en tipo de producto | ⚪ **Hipótesis** |

### 4.2 Factores Estimados (Basados en Hypothesis con Alguna Base)

| Factor | Hypothesis | Supuestos | Validez |
|--------|-----------|----------|---------|
| `volumen_ventas_estimado` | `demanda_observada x TASA_CONVERSION` | Tasa de conversión asumida | ⚠️ **Cuidado** |
| `ingresos_estimados` | `volumen_ventas_estimado x PRECIO` | Basado en `volumen_ventas_estimado` y `precio` | ⚠️ **Cuidado** |
| `lucro_bruto_estimado` | `ingresos_estimados - (volumen_ventas_estimado x COSTO_BASE)` | Si se conoce `COSTO_BASE` | ⚠️ **Cuidado** |

### 4.2 Factores de Confianza

| Factor | Nivel | Justificación |
|---------|-------|--------------|
| `nivel_confianza_general` | 'baja' (0.0 - 0.3), 'media' (0.3 - 0.7), 'alta' (0.7 - 1.0) | Basado en cantidad y calidad de datos observados |
| `fuentes_credibles` | Número de fuentes independientes que coinciden | Conteo de fuentes verificables |
| `datos_recientes` | Fecha del dato más reciente | Meses desde la última actualización |
| `consistencia_interna` | Cuánto coinciden los datos entre sí | Porcentaje de consistencia (0.0 - 1.0) |

## 2. Modelo de Puntuación Comercial

### 5.1 Fórmula de Puntuación Comercial

```
PUNTUACION_COMERCIAL = (
    w1 * normalizar(demanda) +
    w2 * normalizar(competencia) +
    w3 * normalizar(comision) +
    w4 * normalizar(precio) +
    w5 * normalizar(rentabilidad_estimada)
)
```

Donde:
- `w1` - peso de la demanda (ej. 0.30)
- `w2` - peso de la competencia (ej. 0.20) - **invertido** (menor competencia = mejor)
- `w3` - peso de la comisión (ej. 0.25)
- `w4` - peso del precio (ej. 0.15)
- `w5` - peso de la rentabilidad estimada (ej. 0.10)
- **Suma total de pesos = 1.00**

### 5.2 Escala de Puntuación

| Rango | Clasificación | Acción Recomendada |
|-------|---------------|-------------------|
| 0.90 - 1.00 | **Excelente** | Promover activamente |
| 0.75 - 0.89 | **Buena** | Promover con precaución |
| 0.50 - 0.74 | **Aceptable** | Evaluar con precaución |
| 0.25 - 0.49 | **Baja** | Evitar o recolectar más datos |
| 0.00 - 0.24 | **Muy Baja** | No recomendar |

### 5.2 Escenarios de Rentabilidad

| Escenario | Condiciones | Accción Recomendada |
|-----------|-------------|---------------------|
| **Conservador** | Datos limitados, alta incertidumbre | Recolectar más datos, no invertir aún |
| **Medio** | Datos parciales, algunas métricas claras | Probar con inversión pequeña |
| **Optimista** | Datos completos, todas las métricas claras | Invertir con confianza moderada |

## 3. API Endpoints

| Endpoint | Método | Descripción | Autenticación |
|----------|--------|-------------|---------------|
| `/api/v1/profitability` | GET | Listar evaluaciones de rentabilidad | Demo / Auth |
| `/api/v1/profitability` | POST | Crear nueva evaluación | Demo / Auth |
| `/api/v1/profitability/{evaluation_id}` | GET | Obtener evaluación por ID | Demo / Auth |
| `/api/v1/profitability/{evaluation_id}` | PUT | Actualizar evaluación | Demo / Auth |

## 4. Ejemplo de Evaluación de Rentabilidad

```json
{
    "id": "uuid",
    "producto_id": "uuid",
    "nombre_producto": "Producto Ejemplo",
    `escenario_conservador": {
        "demanda": 10,
        "conversion": 0.02,
        "ingresos": 500,
        "costos": 300,
        "lucro": 200,
        "nivel_confianza": 0.3
    },
    "escenario_medio": {
        "demanda": 25,
        "conversion": 0.05,
        "ingresos": 1250,
        "costos": 500,
        "lucro": 750,
        "nivel_confianza": 0.6
    },
    "escenario_optimista": {
        "demanda": 50,
        "conversion": 0.10,
        "ingresos": 2500,
        "costos": 750,
        "lucro": 1750,
        "nivel_confianza": 0.8
    },
    "factores": {
        "demanda_observada": 15,
        "competencia_observada": 8,
        "comision_anunciada": 15.0,
        "precio_observado": 29.99,
        "moneda": "USD"
    },
    "es_demo": False,
    "fecha_evaluacion": "2026-12-15"
```

## 4. Validaciones de Negocio

| Validación | Cuándo Aplicar | Descripción |
|------------|----------------|-------------|
| `escenario_conservador.lucro >= 0 XOR escenario_medio.lucro >= 0` | Siempre | Al menos uno de los escenarios debe ser positivo |
| `nivel_confianza >= 0.5 XOR is_demo = True` | Siempre | Media confianza requiere datos reales |
| `ingresos_optimista > 0` | Siempre | Ingresos optimistas deben ser positivos |
| `costos >= 0` | Siempre | Costos no pueden ser negativos |

## 4. Próximos Pasos NEXUS-003

1. Implementar módulo de ofertas (links a los productos evaluados)
2. Crear endpoints API completos para evaluaciones de rentabilidad
3. Integrar con el módulo de product discovery (enlazar producto → evaluación)
4. Implementar módulo de ofertas y campañas
5. Crear interfaz de visualización de escenarios

---
**Módulo de Evaluación de Rentabilidad NEXUS-003: ✅ ESTRUCTURA INICIAL CREADA**  
**Fecha:** 2026-12-15  
**Elementos implementados:** Fórmula de puntuación comercial, escenarios conservador/medio/optimista, validaciones business  
**Pending:** Datos reales, integración API, integración frontend
