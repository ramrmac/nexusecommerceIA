# Pruebas — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1  
**Resultado:** 32 pruebas pasando

## Tipo de pruebas ejecutadas

Todas las pruebas son de desarrollo/local. No se realizaron pruebas unitarias formales aisladas por capa, ni pruebas de integración contra servicios externos, ni pruebas de sandbox, ni pruebas de producción. No se enviaron mensajes a usuarios reales, ni transacciones financieras, ni operaciones externas.

La base de datos de pruebas es SQLite en memoria (aislada), nunca `backend/nexus.db`.

## Archivos de pruebas

| Archivo | Contenido | Pruebas |
|---------|-----------|---------|
| `backend/tests/conftest.py` | Fixtures compartidos: motor SQLite en memoria, tablas, sesión aislada por prueba con rollback, cliente HTTP (httpx) sobre la app con `get_db` sobrescrito | — |
| `backend/tests/test_health.py` | Health check, base de datos conectada, readiness, liveness | 6 |
| `backend/tests/test_db.py` | Esquema de usuarios y espacios de trabajo, persistencia aislada (no `nexus.db`) | 2 |
| `backend/tests/test_products.py` | Listado de productos, esquema de campos, paginación | 3 |
| `backend/tests/test_auth.py` | Servicio de token (crear/decodificar/inválido), registro, login (contraseña correcta/incorrecta), `/me`, 401 sin token (sin fallback a demo) | 6 |
| `backend/tests/test_ollama.py` | Estado de Ollama (booleano), listado de modelos, generación con `qwen3.5:4b` (omite si Ollama no está disponible) | 3 |
| `backend/tests/test_delegation.py` | Enrutamiento de modelos por tarea, delegación clasificación, delegación análisis técnico, obtener/listar delegaciones | 4 |
| `backend/tests/test_agents.py` | Agente análisis de productos, agente analytics (datos reales vs simulados), agente research (contra Ollama) | 3 |
| `backend/tests/test_workflows.py` | Workflow de análisis de productos, workflow de informe, persistencia de ejecuciones, flujo con agente desconocido falla | 4 |
| `backend/tests/test_approvals.py` | Crear, listar, aprobar, rechazar, auto-aprobación denegada (403), endpoints montados (no 404) | 3 |
| `backend/tests/test_webhooks.py` | Recepción de webhook Pey, idempotencia por `event_id`, campos obligatorios (400) | 2 |

Total: 32 pruebas pasando.

## Cómo ejecutar

Desde `backend/`:

```
python -m pytest tests/ -o asyncio_mode=auto
```

## Base de datos de pruebas

- Motor: `sqlite+aiosqlite:///:memory:` (SQLite en memoria).
- Tablas creadas una vez por sesión de pruebas mediante `Base.metadata.create_all`.
- Cada prueba obtiene una sesión nueva con rollback al finalizar (aislamiento).
- Nunca se escribe en `backend/nexus.db` ni se ejecutan migraciones destructivas.

## Dependencias de pruebas instaladas

`pytest`, `pytest-asyncio`, `httpx` (además de las ya presentes: fastapi, sqlalchemy, uvicorn, pydantic-settings, passlib, python-jose, aiosqlite).

## Errores conocidos no críticos (no bloquean)

- 9 errores de tipo en `src/components/charts/index.tsx` (sobrecargas del `formatter` de recharts). Son preexistentes a NEXUS-004.1, no afectan al runtime (`vite build` exitoso) y se documentan como pendientes no críticos con justificación técnica.
