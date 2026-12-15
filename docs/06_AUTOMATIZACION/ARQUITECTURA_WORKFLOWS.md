# Arquitectura de Workflows — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** IMPLEMENTADA_NO_VERIFICADA

## 1. Propósito

Documenta el estado real de los workflows (definiciones, ejecución, estados, reintentos, recuperación de errores, aprobaciones humanas, auditoría) dentro de NEXUS-004.

## 2. Estado real (evidencia de código)

- **backend/app/models/workflow.py:** modelo de datos de workflows definido (150 líneas): campos de definición de workflow, estados y relación con ejecuciones.
- **backend/app/api/v1/endpoints/workflows.py:** existe archivo (584 líneas) con endpoints de workflows (listar, crear, obtener, actualizar, eliminar, ejecutar, obtener ejecución). **No está montado en `router.py`** (devuelve 404 en `/api/v1/workflows/*`).
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`.
- **backend/app/api/v1/endpoints/webhooks.py:** menciona "Trigger workflows" al recibir un webhook, pero el webhook no está montado.
- No hay motor de ejecución de workflows, ni máquina de estados, ni reintentos automáticos, ni recuperación de errores implementada en código ejecutable.
- No hay definición de workflow cargada ni ejecución registrada en la base de datos.

## 3. Qué está implementado

- Modelo de datos de workflows.
- Endpoints de workflows definidos (no expuestos).

## 4. Qué NO está implementado / limitaciones

- Endpoints de workflows no montados (404): no se puede crear ni ejecutar un workflow vía API.
- No hay motor de ejecución (no hay proceso que lleve un workflow de definición a estados de ejecución).
- No hay reintentos ni recuperación de errores de workflow.
- No hay definiciones de workflow cargadas.
- No hay ejecución registrada ni historial.
- No hay integración con webhooks para disparar workflows (webhook no montado).

## 5. Archivos relevantes

- `backend/app/models/workflow.py`
- `backend/app/api/v1/endpoints/workflows.py`
- `backend/app/api/v1/router.py`
- `backend/app/api/v1/endpoints/webhooks.py`

## 6. Próximos pasos / bloqueos

- Montar el router de workflows para exponer los endpoints.
- Implementar motor de ejecución, estados, reintentos y recuperación antes de considerar workflows operativos.
- No declarar workflows funcionando sin al menos una ejecución completada verificada.

---
**Estado NEXUS-004:** IMPLEMENTADA_NO_VERIFICADA — modelo y endpoints definidos, no montados, sin motor de ejecución ni definiciones cargadas.
