# Aprobaciones — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** IMPLEMENTADA_NO_VERIFICADA

## 1. Propósito

Documenta el estado real del sistema de aprobaciones humanas (aprobación de tareas de agente, capacidades que requieren aprobación, centro de aprobaciones, auditoría de aprobaciones).

## 2. Estado real (evidencia de código)

- **backend/app/models/agent.py:** `AgentCapability.requires_human_approval` (booleano) y `AgentTask.requires_approval`, `AgentTask.approved_by`, `AgentTask.approved_at`. Campos de modelo sin lógica de flujo de aprobación asociada.
- **backend/app/api/v1/endpoints/agents.py:** endpoints para crear tareas con `requires_approval` y capacidades con `requires_human_approval`, pero **no hay endpoint de aprobación/rechazo** ni endpoint montado (404).
- **backend/app/models/audit.py:** modelo de auditoría existe para registrar acciones, pero no hay eventos de aprobación registrados.
- **src/:** no existe página ni componente de "Centro de aprobaciones" en el frontend (páginas existentes: Dashboard, Products, MarketIntelligence).
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`.
- Cero aprobaciones registradas en la base de datos.

## 3. Qué está implementado

- Campos de datos para solicitar aprobación (`requires_approval`, `approved_by`, `approved_at`, `requires_human_approval`).
- Modelo de auditoría disponible.

## 4. Qué NO está implementado / limitaciones

- No hay endpoint para aprobar o rechazar una tarea/capacidad.
- No hay centro de aprobaciones en el frontend.
- No hay notificación de pendientes de aprobación.
- No hay auditoría de aprobaciones (ninguna aprobación registrada).
- Los campos de aprobación no afectan el flujo de ejecución (las tareas no se ejecutan).
- Endpoints de agente no montados (404).

## 5. Archivos relevantes

- `backend/app/models/agent.py` (campos de aprobación)
- `backend/app/models/audit.py`
- `backend/app/api/v1/endpoints/agents.py` (no montado)
- `backend/app/api/v1/router.py`

## 6. Próximos pasos / bloqueos

- Montar el router de agentes e implementar endpoint de aprobación/rechazo.
- Implementar el centro de aprobaciones en el frontend.
- Registrar eventos de aprobación en auditoría.
- No considerar el sistema de aprobaciones operativo sin al menos una aprobación registrada.

---
**Estado NEXUS-004:** IMPLEMENTADA_NO_VERIFICADA — campos de datos definidos, sin flujo de aprobación, sin centro de aprobaciones, sin registros.
