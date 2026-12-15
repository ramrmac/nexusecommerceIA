# Estado de Automatización — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** PARCIAL

## 1. Propósito

Resumen del estado real de la automatización (workflows, agentes, aprobaciones, integraciones) en NEXUS-004.

## 2. Tabla de estado por capacidad

| Capacidad | Clasificación | Evidencia | Comentario |
|-----------|--------------|-----------|------------|
| Workflows (definición) | IMPLEMENTADA_NO_VERIFICADA | `workflow.py`, `workflows.py` no montado | Sin motor ni definiciones cargadas |
| Workflows (ejecución) | NO_IMPLEMENTADA | No hay motor de ejecución | Sin reintentos ni recuperación |
| Agentes IA (registro) | IMPLEMENTADA_NO_VERIFICADA | `agent.py`, `agents.py` no montado (404) | Cero agentes registrados |
| Agentes IA (ejecución) | NO_IMPLEMENTADA | No hay llamada a modelo | Sin tareas ejecutadas |
| Delegación a Ollama | NO_IMPLEMENTADA | `config.py` solo URLs; `TODO` en health | Sin cliente HTTP |
| Aprobaciones humanas | IMPLEMENTADA_NO_VERIFICADA | Campos `requires_approval` en modelo | Sin endpoint ni centro de aprobaciones |
| Memoria CVA | NO_IMPLEMENTADA | `CVA_VAULT_PATH = None` | Sin servicio de memoria |
| Webhooks (disparo de automatización) | IMPLEMENTADA_NO_VERIFICADA | `webhooks.py` no montado (404) | Sin secretos ni eventos |
| Integraciones externas (Pey/CoDi, WhatsApp, afiliados) | NO_IMPLEMENTADA | Placeholders vacíos en `config.py` | Sin adaptadores ni credenciales |

## 3. Qué está verificado como funcionando

- Arranque del backend y base de datos sqlite conectada.
- Modelos de datos de automatización definidos (agentes, workflows, pagos, auditoría).
- Endpoint `/api/v1/products` (datos simulados) y `/api/v1/health/db` operativos.

## 4. Qué NO está implementado / limitaciones

- Ningún endpoint de automatización (agentes, workflows, pagos, webhooks) está montado; todos devuelven 404.
- No hay motor de ejecución de workflows ni de tareas de agente.
- No hay delegación a Ollama ni a otro modelo.
- No hay centro de aprobaciones ni aprobaciones registradas.
- No hay pruebas automatizadas (`backend/tests/` vacío).
- Frontend usa datos simulados (`mockData.ts`), no automatización real.

## 5. Archivos relevantes

- `backend/app/api/v1/router.py`
- `backend/app/models/agent.py`, `backend/app/models/workflow.py`, `backend/app/models/audit.py`
- `backend/app/api/v1/endpoints/agents.py`, `workflows.py`, `webhooks.py`, `payments.py`
- `src/services/mockData.ts`

## 6. Próximos pasos / bloqueos

- Montar los routers de automatización en `router.py`.
- Implementar motores de ejecución y delegación antes de declarar automatización operativa.
- No declarar capacidades automatizadas sin ejecución verificada.

---
**Estado NEXUS-004:** PARCIAL — modelos definidos y base verificada; automatización crítica no implementada ni montada.
