# Estado de Ollama — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1  
**Estado:** FUNCIONAL (verificado contra servicio local real)

## Configuración

- `backend/app/core/config.py`: `OLLAMA_BASE_URL = "http://localhost:11434"`, `OLLAMA_DEFAULT_MODEL = "qwen3.5:4b"`.
- URL configurable mediante variable de entorno / Pydantic Settings.

## Servicio verificado

Al momento de la ejecución, el servicio Ollama estaba disponible en `http://localhost:11434`.

## Modelos instalados (verificados)

| Modelo | Tamaño | Cuantización | Familia |
|--------|--------|--------------|---------|
| qwen3.5:9b | 9.0B | Q4_K_M | qwen35 |
| qwen3.5:4b | 4.2B | Q4_K_M | qwen35 |
| qwen2.5-coder:7b | 7.6B | Q4_K_M | qwen2 |
| qwen-66k:latest (qwen3.5:9b) | 9.0B | Q4_K_M | qwen35 |
| qwen-32k:latest (qwen3.5:9b) | 9.0B | Q4_K_M | qwen35 |

## Cliente implementado

`backend/app/services/ollama.py` (`OllamaClient`):

- `is_available()`: consulta estado de Ollama (`/api/tags`).
- `available_models()`: lista modelos instalados.
- `ensure_model(model)`: valida que un modelo exista antes de usarlo.
- `generate(prompt, model, system, temperature, max_tokens, stream)`: POST `/api/generate`.
- `chat(messages, model, temperature, max_tokens)`: POST `/api/chat`.
- Timeouts configurables (60s por defecto para generación).
- Registro de duración, modelo y estado en logs (nunca se registra el contenido de los prompts ni credenciales).
- Instancia compartida `ollama_client` con la configuración de la aplicación.

## Endpoints montados

`backend/app/api/v1/endpoints/ollama.py` (prefijo `/ollama`):

- `GET /ollama/status`: disponibilidad, URL base, modelo por defecto.
- `GET /ollama/models`: modelos instalados.
- `POST /ollama/generate`: ejecuta tarea de generación (503 si Ollama no disponible, 502 si error de generación).

## Health

`GET /api/v1/health/ollama`: disponible, modelo por defecto, modelos. El `GET /api/v1/health/ready` incluye Ollama en las verificaciones (aparece como `disconnected` si no responde, no como operativo).

## Pruebas

`backend/tests/test_ollama.py`: estado booleano, listado de modelos (incluye el predeterminado), generación con `qwen3.5:4b` (respuesta no vacía, estado `ok`, duración >= 0). Se omiten si Ollama no está disponible.

## Limitaciones

- Ollama es un servicio local; si no está en ejecución, las delegaciones a modelos locales fallan de forma controlada (estado `error`) y se documentan.
- No se asume que Ollama esté ejecutándose; el cliente lo comprueba antes de usar.
