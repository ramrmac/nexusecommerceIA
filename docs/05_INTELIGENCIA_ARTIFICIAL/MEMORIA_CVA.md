# Memoria CVA — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** NO_IMPLEMENTADA

## 1. Propósito

Documenta el estado real de la memoria CVA (Contexto/Vectores/Asistente, u Obsidian vault) en NEXUS-004.

## 2. Estado real (evidencia de código)

- **backend/app/core/config.py:** `CVA_VAULT_PATH: Optional[str] = None`. Sin ruta de vault configurada.
- **backend/:** NO existe servicio de memoria CVA, ni índice de vectores, ni integración con Obsidian, ni persistencia de memoria de agentes.
- **backend/app/models/agent.py:** el modelo de agente tiene campos `use_cva` y `memory_window`, pero no hay código que los consuma para leer/escribir memoria.
- No hay endpoint de memoria, ni consulta de contexto previo, ni almacenamiento de interacciones.

## 3. Qué está implementado

- Campo de configuración `CVA_VAULT_PATH` (sin valor).
- Campos `use_cva` / `memory_window` en el modelo de agente (sin uso).

## 4. Qué NO está implementado / limitaciones

- No hay ruta de vault CVA/Obsidian configurada.
- No hay servicio de memoria de agentes.
- No hay índice de vectores ni búsqueda semántica.
- No hay persistencia ni recuperación de contexto de conversación.
- Los campos `use_cva` y `memory_window` no afectan el comportamiento del sistema.

## 5. Archivos relevantes

- `backend/app/core/config.py` (campo `CVA_VAULT_PATH`)
- `backend/app/models/agent.py` (campos `use_cva`, `memory_window`)

## 6. Próximos pasos / bloqueos

- Bloqueado: requiere definir la ruta del vault CVA e implementar el servicio de memoria antes de usarlo.
- No declarar memoria CVA operativa sin implementación ni pruebas.

---
**Estado NEXUS-004:** NO_IMPLEMENTADA — solo placeholders de configuración; sin servicio de memoria ni vault.
