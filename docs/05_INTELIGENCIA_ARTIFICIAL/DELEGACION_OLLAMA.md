# Delegación a Ollama — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** NO_IMPLEMENTADA

## 1. Propósito

Documenta el estado real de la delegación de ejecución de modelos a Ollama dentro de NEXUS-004.

## 2. Estado real (evidencia de código)

- **backend/app/core/config.py:** `OLLAMA_BASE_URL = "http://localhost:11434"` y `OLLAMA_DEFAULT_MODEL = "qwen3.5:4b"`. Solo valores de configuración, sin uso en código.
- **backend/app/api/v1/endpoints/agents.py:** el modelo de agente tiene campo `model` (por defecto `"qwen3.5:9b"` en el schema de creación), pero **no existe ningún cliente HTTP** (`httpx`, `requests`, `aiohttp`) que llame a Ollama ni lógica de delegación de prompts.
- **backend/app/api/v1/endpoints/health.py:** comentario `TODO: Add Redis, Ollama, Pey API checks when configured` — Ollama no se verifica en el health check.
- **pyproject.toml:** `httpx` está listado como dependencia, pero no se importa ni usa en el backend para llamar a Ollama.
- No hay endpoint de generación/completión de texto, ni delegación de tareas de agente a Ollama, ni validación de resultados del modelo.
- Ollama no está en ejecución como servicio verificado (no se probó conexión a `http://localhost:11434`).

## 3. Qué está implementado

- Configuración de URL y modelo por defecto de Ollama en `config.py`.
- Campo `model` en el schema y modelo de agente.

## 4. Qué NO está implementado / limitaciones

- No hay cliente HTTP a Ollama.
- No hay endpoint de delegación de modelo.
- No hay tarea de agente delegada a Ollama ejecutada.
- No hay validación de resultados de Ollama.
- No hay manejo de errores de conexión a Ollama.
- No hay fallback si Ollama no está disponible.

## 5. Archivos relevantes

- `backend/app/core/config.py` (sección AI/ML)
- `backend/app/api/v1/endpoints/agents.py`
- `backend/app/api/v1/endpoints/health.py`
- `pyproject.toml` (dependencia `httpx` sin uso)

## 6. Próximos pasos / bloqueos

- Bloqueado: requiere implementar el cliente de llamada a Ollama y montar los endpoints de agente antes de delegar cualquier tarea.
- No usar Ollama para tareas reales sin validar conectividad y resultados.

---
**Estado NEXUS-004:** NO_IMPLEMENTADA — solo configuración vacía; sin cliente, sin delegación, sin ejecución verificada.
