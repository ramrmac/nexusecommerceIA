# Registro de Agentes — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** IMPLEMENTADA_NO_VERIFICADA

## 1. Propósito

Documenta el registro de agentes definidos y su estado real en la base de datos de NEXUS-004.

## 2. Estado real (evidencia de código)

- **backend/app/models/agent.py:** define `Agent` con campos `id`, `name`, `slug`, `description`, `type` (`AgentType`: `AFFILIATE` y otros), `status` (`AgentStatus`), `system_prompt`, `model`, `temperature`, `max_tokens`, `tools`, `config`, `can_delegate`, `delegation_rules`, `memory_enabled`, `memory_window`, `use_cva`, `workspace_id`, `total_executions`, `success_rate`, `average_duration_ms`, `last_execution_at`, `error_rate`, `total_cost`, `created_at`, `updated_at`.
- Define `AgentCapability` con `name`, `description`, `input_schema`, `output_schema`, `requires_human_approval`, `estimated_duration_ms`, `cost_estimate`.
- Define `AgentTask` con `objective`, `input_data`, `context`, `status` (`PENDING`, `QUEUED`, ...), `model_used`, `tokens_input`, `tokens_output`, `cost`, `output_data`, `error_message`, `requires_approval`, `approved_by`, `approved_at`, `delegation_id`, `started_at`, `completed_at`, `duration_ms`.
- Define `AgentCollaboration` con `from_agent_id`, `to_agent_id`, `type` (`SEQUENTIAL`, `PARALLEL`), `config`, `condition`, `is_active`, `priority`.
- **backend/app/api/v1/endpoints/agents.py:** endpoints para registrar, listar, actualizar y eliminar agentes, capacidades, tareas y colaboraciones (no montados).
- **Base de datos `nexus.db`:** al arrancar el backend se ejecuta `init_db` (`Base.metadata.create_all`). No se insertó ningún agente (tabla de agentes vacía; sin ejecuciones, sin colaboraciones).
- No hay agente coordinador registrado ni agentes especializados dados de alta.

## 3. Qué está implementado

- Esquema de base de datos para agentes, capacidades, tareas y colaboraciones.
- Endpoints CRUD definidos (no expuestos por falta de montaje en el router).

## 4. Qué NO está implementado / limitaciones

- Cero agentes registrados en la base de datos.
- Cero capacidades definidas por agente.
- Cero tareas de agente creadas o ejecutadas.
- Cero colaboraciones entre agentes.
- Endpoints no accesibles (404).
- No hay registro de ejecución ni historial de resultados.

## 5. Archivos relevantes

- `backend/app/models/agent.py`
- `backend/app/api/v1/endpoints/agents.py`
- `backend/nexus.db` (base de datos vacía de agentes)

## 6. Próximos pasos / bloqueos

- Montar el router de agentes para exponer el registro.
- Dar de alta al menos un agente coordinador y sus capacidades para validar el registro.
- No declarar agentes operativos sin al menos una tarea ejecutada con resultado.

---
**Estado NEXUS-004:** IMPLEMENTADA_NO_VERIFICADA — esquema definido, cero agentes registrados, endpoints no montados.
