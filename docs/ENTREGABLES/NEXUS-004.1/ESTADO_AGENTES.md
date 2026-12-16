# Estado de Agentes — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1  
**Estado:** 3 AGENTES FUNCIONALES (verificados con pruebas)

## Arquitectura

Se implementaron tres agentes concretos y ejecutables (no diez agentes vacíos). No se expusieron endpoints de agentes hasta tener servicio funcional con pruebas (los endpoints de agentes siguen sin montarse en `router.py`; se ejecutan directamente mediante `app/services/agent_service.py`).

Los agentes se crean por defecto si no existen (`ensure_default_agents`) y cada ejecución se registra como `AgentTask` con: identificador, tipo, estado, tarea, modelo usado, resultado, errores, fecha y duración.

## Agente A — Research Agent

- Recibe una solicitud de investigación (objetivo, entrada, contexto).
- Organiza el objetivo.
- Delega extracción/clasificación a Ollama (`qwen3.5:4b`, tarea `extraccion`).
- Devuelve resultado estructurado: objetivo, hallazgos, fuentes, limitaciones, modelo usado.
- Identifica limitaciones (modelo local sin acceso a internet; verificar fuentes críticas).
- Modelo por defecto en definición: `qwen3.5:9b`.

## Agente B — Product Analysis Agent

- Recibe productos existentes.
- Analiza atributos disponibles (precio, comisión, categoría, red, estado).
- Evalúa oportunidades mediante reglas explicables: estado activo, rango de precio, comisión mínima, categoría.
- Calcula una puntuación justificada por producto.
- No inventa comisiones ni demanda (usa los valores declarados en el producto).
- Devuelve recomendaciones con puntuación y justificación.

## Agente C — Analytics Agent

- Consulta datos existentes proporcionados.
- Calcula indicadores: conteo, total, promedio, mínimo, máximo.
- Genera informe estructurado.
- Distingue datos reales de simulados (`is_real_data` según `data_source`).
- Registra limitaciones (sobre los datos proporcionados; no se infiere demanda ni comisiones reales).

## Registro de ejecución

Cada agente registra en `AgentTask`:

- Identificador (`id`).
- Tipo (`type`).
- Estado (`PENDING` / `RUNNING` / `COMPLETED` / `FAILED`).
- Tarea (`objective`).
- Modelo utilizado (`model_used`).
- Resultado (`output_data`).
- Errores (`error_message`).
- Fecha (`completed_at`).
- Duración (`duration_ms`).

## Pruebas

`backend/tests/test_agents.py`:

- `test_product_analysis_agent`: filtra por comisión y categoría; productos pausados no se recomiendan; justificación y puntuación presentes.
- `test_analytics_agent_real_vs_simulado`: distingue datos reales vs simulados; indicadores correctos.
- `test_research_agent`: ejecuta contra Ollama real; devuelve hallazgos, limitaciones y modelo.

## Limitaciones

- Los endpoints de agentes (`/api/v1/agents/*`) siguen sin montarse en `router.py`; la ejecución se realiza por servicio directo. Se dejaron sin montar por no tener aún contratos de exposición finales ni pruebas de endpoints HTTP.
- Research Agent depende de Ollama; si Ollama no está disponible, la tarea falla con estado `error` (no se finge respuesta).
