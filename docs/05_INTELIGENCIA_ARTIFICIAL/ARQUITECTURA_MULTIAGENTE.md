# Arquitectura Multiagente — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** IMPLEMENTADA_NO_VERIFICADA

## 1. Propósito

Documenta el estado real de la arquitectura de agentes IA (coordinador, agentes especializados, contratos de entrada/salida, herramientas, permisos, registro de ejecución, delegación a Ollama, validación de resultados).

## 2. Estado real (evidencia de código)

- **backend/app/models/agent.py:** modelos de datos de agentes definidos: `Agent`, `AgentType`, `AgentStatus`, `AgentCapability`, `AgentTask`, `AgentTaskStatus`, `AgentCollaboration`, `CollaborationType`. Incluye campos `can_delegate`, `delegation_rules`, `model`, `use_cva`, `memory_enabled`, `memory_window`, `delegated_from_agent_id`.
- **backend/app/api/v1/endpoints/agents.py:** CRUD completo de agentes, capacidades, tareas y colaboraciones (listar, crear, obtener, actualizar, eliminar). No incluye llamada a modelo ni lógica de ejecución de tareas.
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`. Los endpoints de agentes (`/api/v1/agents/*`) **no están montados** (devuelven 404).
- **backend/app/core/config.py:** `OLLAMA_BASE_URL = "http://localhost:11434"`, `OLLAMA_DEFAULT_MODEL = "qwen3.5:4b"`. Solo configuración, sin cliente HTTP ni delegación.
- **backend/app/api/v1/endpoints/health.py:** comentario `TODO: Add Redis, Ollama, Pey API checks when configured`.
- **src/services/mockData.ts:** frontend simula agentes con datos de prueba; no consume el backend de agentes.
- No hay agente coordinador en ejecución, ni agentes especializados desplegados, ni herramientas conectadas, ni registro de ejecuciones reales.

## 3. Qué está implementado

- Modelos de datos de agentes, capacidades, tareas y colaboraciones.
- Endpoints CRUD de agentes (definidos, no montados).
- Campos de delegación (`can_delegate`, `delegation_rules`, `delegated_from_agent_id`) en el modelo.
- Configuración de Ollama (URL y modelo por defecto, sin uso).

## 4. Qué NO está implementado / limitaciones

- Endpoints de agentes no montados (404): no se pueden crear ni ejecutar agentes vía API.
- No hay llamada a Ollama ni a ningún modelo de lenguaje (sin cliente `httpx` a `/api/chat` o similar).
- No hay ejecución de tareas de agente (tareas se crean pero nunca se procesan).
- No hay agente coordinador activo ni agentes especializados en producción.
- No hay validación automática de resultados de agentes.
- No hay registro de ejecución real (sin tareas completadas).
- Delegación a Ollama: NO implementada.

## 5. Archivos relevantes

- `backend/app/models/agent.py`
- `backend/app/api/v1/endpoints/agents.py`
- `backend/app/api/v1/router.py`
- `backend/app/core/config.py`

## 6. Próximos pasos / bloqueos

- Bloqueado: requiere montar el router de agentes y conectar la ejecución a un modelo (Ollama u otro) antes de considerar la arquitectura operativa.
- No declarar agentes funcionales sin una ejecución real verificada.

---
**Estado NEXUS-004:** IMPLEMENTADA_NO_VERIFICADA — modelos y CRUD definidos, endpoints no montados, sin ejecución ni delegación a Ollama.
