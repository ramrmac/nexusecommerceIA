# Módulo de Agentes de Inteligencia Comercial - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-003  
**Estado:** ✅ Infraestructura preparada, tareas delimitadas

## 1. Propósito

Preparar contratos y responsabilidades para futuros agentes de inteligencia comercial. En esta fase implementamos únicamente la infraestructura y las tareas que pueden operar con seguridad sobre los módulos ya construidos.

Nemotron coordina y valida. Qwen puede ejecutar subtareas delimitadas.

No permitamos que un agente publique ofertas, contacte comerciantes, contrate servicios o gaste dinero sin autorización explícita.

## 2. Agentes Previstos

| Agente | Objetivo | Entradas | Salidas Estructuradas | Herramientas Autorizadas | Límites | Validaciones | Registro de Ejecución | Nivel de Confianza | Revisión Humana |
|--------|----------|----------|----------------------|----------------------|---------|-------------|----------------------|-------------------|-----------------|
| `Market Research Agent` | Investigación de nichos y tendencias | Datos de mercado, tendencias | `reporte_nicho`: {nichos: [], fuentes: [], nivel_confianza: float} | Búsqueda web local, bases de datos | Sin publicar ofertas, sin contactar comerciantes | Validar fuentes, marcar hipótesis | Tabla de ejecución | 0.3 - 0.7 | Revisión requerida |
| `Niche Discovery Agent` | Descubrimiento de subnichos | Datos de nichos, segmentación | `reporte_subnicho`: {subnichos: [], oportunidades: [], nivel_confianza: float} | Análisis de datos, clasificación | Sin automaciones, sin gasto | Clasificar y validar | Tabla de ejecución | 0.3 - 0.6 | Revisión requerida |
| `Product Discovery Agent` | Descubrimiento y evaluación de productos | Catálogo de productos, comisiones | `reporte_producto`: {producto: {}, compatibilidades: [], nivel_confianza: float} | Búsqueda en catálogo, verificación de comisiones | Sin precios inventados, sin enlaces falsos | Verificar datos, marcar NULL | Tabla de ejecución | 0.3 - 0.7 | Revisión requerida |
| `Affiliate Analysis Agent` | Análisis de redes y programas afiliados | Redes, programas, comisiones | `reporte_afiliate`: {redes: [], programas: [], comisiones: [], nivel_confianza: float} | Búsqueda en afiliate_networks, affiliate_programs | Sin automáticas de afiliación, sin acuerdos sin autorización | Verificar credenciales, marcar NULL | Tabla de ejecución | 0.3 - 0.6 | Revisión requerida |
| `Profitability Agent` | Cálculo de rentabilidad | Datos de producto, comisiones, conversión | `reporte_rentabilidad`: {escenarios: {conservador: {}, medio: {}, optimista: {}}, nivel_confianza: float} | Cálculos matemáticos, normalización | Sin datos inventados, fórmulas validadas | Validar formulas, marcar hipótesis | Tabla de ejecución | 0.3 - 0.6 | Revisión requerida |
| `Offer Creation Agent` | Propuesta de ofertas | Datos de producto, beneficios, público | `reporte_oferta`: {titulo: [], propuesta_valor: [], beneficios: [], cta: []} | Análisis de texto, síntesis | Sin inventar descuentos, promociones | Verificar datos, marcar NULL | Tabla de ejecución | 0.3 - 0.5 | Revisión requerida |
| `Campaign Strategy Agent` | Estrategia de campañas | Datos de mercado, ofertas, objetivos | `reporte_campana`: {objetivo, canal, presupuesto_planificado, periodos, indicadores: []} | Análisis de datos, combinación de canales | Sin conectar plataformas publicitarias, sin gasto automático | Validar datos, marcar hipótesis | Tabla de ejecución | 0.3 - 0.6 | Revisión requerida |
| `Funnel Optimization Agent` | Optimización de funnels | Datos de embudos, eventos, conversiones | `reporte_funnel`: {embudo_id, etapas: [], conversiones: [], nivel_confianza: float} | Análisis de funnels, eventos | Sin publicar ofertas, sin contacto con comerciantes | Validar eventos, marcar hipótesis | Tabla de ejecución | 0.3 - 0.6 | Revisión requerida |

## 2. Contratos de Tarea

Cada tarea delegada debe incluir:

- **Objetivo:** Qué se espera lograr.
- **Entradas:** Datos y archivos de entrada.
- **Salidas Estructuradas:** Formato JSON definido de salida.
- **Herramientas Autorizadas:** Qué módulos o bases de datos puede acceder.
- **Límites:** Qué está prohibido hacer.
- **Resultado Esperado:** Qué se debe entregar al final.
- **Criterios de Aceptación:** Qué debe cumplirse para considerar la tarea completa.
- **Nivel de Confianza:** 0.0 - 1.0 auto-documentado.
- **Validación:** Quien validará el resultado (Nemotron/Qwen humano).

**Ejemplo de contrato de tarea:**
```json
{
  "objetivo": "Identificar nichos con alta oportunidad y baja competencia",
  "entradas": [{ "fuente": "mercado_nicho", "filtros": { "saturacion": "low", "tendencia": "rising" } }],
  "salidas_estructuradas": {
    "reporte_nicho": {
      "nichos": [{ "id": "...", "nombre": "...", "oportunidad": "alta", "saturacion": "low" }],
      "fuentes": ["fuente1", "fuente2"],
      "nivel_confianza": 0.6
    }
  },
  "herramientas_autorizadas": ["modulo_mercado_nicho"],
  "limites": ["sin_publicar_ofertas", "sin_contactar_comerciantes", "sin_automatas"],
  "resultado_esperado": "Lista de 3-5 nichos con alta oportunidad y baja competencia",
  "criterios_aceptacion": "Al menos 3 nichos cumplen los filtros de saturacion y tendencia",
  "nivel_confianza": 0.6,
  "validacion_por": "Nemotron"
}
```

## 3. Ejecución de Tareas

### 3.1 Formato de Solicitud de Tarea

```bash
# Solicitud a Nemotron para delegar tarea
nemotron_task --objetivo "Identificar nichos rentables" \
               --entradas "modulo_mercado_nicho:filtros" \
               --salidas "reporte_nicho:JSON" \
               --herramientas "modulo_mercado_nicho" \
               --limites "sin_publicar_ofertas,sin_contactar_comerciantes" \
               --resultado_esperado "Lista numerada de nichos" \
               --criterios_aceptacion "Al menos 3 nichos con saturacion baja y tendencia rising" \
               --nivel_confianza 0.6 \
               --validacion_por "Nemotron"
```

### 3.2 Ejecución por Qwen

Qwen recibe la tarea desglosada y ejecuta las subtareas delimitadas:

```bash
# Qwen ejecuta clasificación de nichos
qwen_classify_niches --input "modulo_mercado_nicho:filtros" \
                     --output "reporte_nicho:JSON" \
                     --herramientas "busqueda_datos, analisis_clasificacion" \
                     --limites "sin_datos_inventados,marcar_NULll" \
                     --nivel_confianza 0.6
```

### 3.3 Validación por Nemotron

Nemotron revisa y valida los resultados antes de incorporarlos:

```bash
nemotron_validate --task "Identificar nichos rentables" \
                   --resultado "reporte_nicho:JSON" \
                   --validacion "fuentes_verificadas, datos_observados" \
                   --aprobado true|false
```

## 4. Límites y Restricciones

| Restricción | Descripción |
|-------------|-------------|
| **Sin publicación automática** | Ningún agente puede publicar ofertas, campañas o contenido sin autorización explícita |
| **Sin contacto directo** | Ningún agente puede contactar comerciantes, comerciantes o terceros |
| **Sin gasto automático** | Ningún agente puede autorizar gastos, suscripciones o pagos |
| **Sin scraping externo** | Ningún agente puede realizar scraping de webs externas no autorizadas |
| **Sin datos inventados** | Ningún agente puede inventar fuentes, precios, enlaces o comisiones |
| **Validación humana requerida** | Cualquier resultado con `nivel_confianza < 0.7` requiere revisión humana |
| **Registro de ejecución** | Toda tarea debe dejar registro en tabla de ejecución con marca de tiempo |

## 5. Ejemplo de Ejecución de Tarea

```bash
# 1. Nemotron solicita tarea a Qwen
nemotron --task "Analizar rentabilidad de productos en categoría X" \
         --entradas "modulo_rentabilidad:datos_producto" \
         --salidas "reporte_rentabilidad:JSON" \
         --herramientas "modulo_rentabilidad" \
         --limites "sin_datos_inventados,validar_formulas" \
         --resultado_esperado "reporte con 3 escenarios (conservador/medio/optimista)" \
         --nivel_confianza 0.7 \
         --validacion_por "Nemotron"

# 2. Qwen ejecuta el análisis
qwen --analyze "modulo_rentabilidad:datos_producto" \
      --output "reporte_rentabilidad:JSON" \
      --calcular "escenarios_conservador_medio_optimista" \
      --marcar "hipótesis_con_fondamento" \
      --nivel_confianza 0.6

# 3. Nemotron valida el resultado
nemotron --validate "reporte_rentabilidad:JSON" \
          --check "fondos_observados, formula_validada" \
          --aprobado true
```

## 5. Próximos Pasos NEXUS-003

1. Implementar la infraestructura de registro de ejecución de tareas
2. Crear endpoints API para consultar resultados de agentes
3. Integrar con el módulo de rentabilidad (para el Profitability Agent)
4. Integrar con el módulo de nichos (para el Niche Discovery Agent)
5. Documentar casos de uso y límites claros

---
**Módulo de Agentes de Inteligencia Comercial NEXUS-003: ✅ INFRAESTRUCTURA PREPARADA**  
**Fecha:** 2026-12-15  
**Contratos de tarea:** Definidos con entradas, salidas, límites y validaciones  
**Agentes preparados:** 8 roles con contratos completos  
**Pending:** Ejecución real de tareas, integración con módulos, integración frontend
