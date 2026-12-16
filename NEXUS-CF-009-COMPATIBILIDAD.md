# NEXUS-CF-009-COMPATIBILIDAD

> Fase: auditoría y diseño. No se autoriza migración de producción ni eliminación de componentes existentes.

## Objetivo

Evaluar si FastAPI + SQLAlchemy + el driver D1 custom pueden ejecutarse correctamente en Cloudflare Python Workers, y qué cambios serían necesarios.

## Estado actual del código

### Backend (Python Workers)
- `workers_entry.py` usa `workers.asgi.entrypoint(app)` — el adaptador oficial de Cloudflare para ASGI. Esto es compatible con Python Workers.
- `backend/app/main.py` crea la app FastAPI con bindings (`DB`, `RATE_LIMIT_KV`, `AI`) inyectados como argumentos.
- `backend/app/core/database_d1.py` implementa un dialecto y engine custom (`D1Dialect`, `D1AsyncEngine`, `D1Connection`, `D1Transaction`) que envuelven el API de `D1Database` de Cloudflare.
- `backend/app/core/config.py` usa `pydantic-settings` con `env_file = ".env"`. Los secrets (`SECRET_KEY`, `PEY_API_KEY`, etc.) se leen de variables de entorno, no están hardcodeados.

### Dependencias (`requirements.txt`)
Ya filtradas para Cloudflare Workers: no incluye `uvicorn`, `aiosqlite`, `asyncpg`, `bcrypt`, `python-jose`, `passlib`, `greenlet`, `slowapi`. Incluye `fastapi`, `starlette`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `alembic`, `httpx`, `email-validator`.

### Frontend
- React + TypeScript + Vite, build a `dist/`.
- `wrangler.toml` ya configura `[assets] directory = "dist"` con binding `ASSETS`.

## Evaluación de compatibilidad

| Componente | Estado | Comentario |
|------------|--------|------------|
| FastAPI sobre Python Workers (`asgi.entrypoint`) | Pendiente de prueba | Adaptador oficial, debería funcionar. |
| SQLAlchemy ORM (modelos) | Parcial | Los modelos usan `postgresql.UUID` y `DateTime(timezone=True)`; D1 es SQLite-compatible, por lo que hay que verificar mapeo de tipos. |
| Driver D1 custom (`database_d1.py`) | Pendiente de prueba | No es una engine SQLAlchemy real; es un wrapper. Hay que probar consultas reales. |
| Transacciones D1 | Parcial | D1 soporta transacciones mediante `db.batch()` o `db.exec()` en secuencia; el wrapper `D1Transaction` debe validarse. |
| pydantic-settings + `.env` | OK en local | En Workers no se lee `.env`; los secrets se inyectan via `wrangler secret put` o Dashboard. |
| `bcrypt` / `python-jose` | Excluidos | Ya están excluidos de `requirements.txt`; hay que usar alternativas compatibles (ej. `passlib` sin bcrypt, o hashing ligero). |
| `httpx` para llamadas a Pey API | Pendiente | `httpx` debería funcionar en Workers, pero hay que verificar TLS y timeouts. |

## Hallazgos de riesgo

1. **`UUIDMixin` usa `PG_UUID(as_uuid=True)`** (dialecto PostgreSQL) en `backend/app/models/base.py`. D1 no es PostgreSQL; los UUID se almacenan como `BLOB` en el esquema D1 (`scripts/d1_schema.sql`). Hay una incompatibilidad entre los modelos SQLAlchemy y el esquema D1 que debe resolverse antes de desplegar.
2. **El driver D1 custom no es una engine SQLAlchemy real**. Algunas operaciones de SQLAlchemy (por ejemplo, `session.execute(select(Model))`) pueden no funcionar como se espera sobre `D1Dialect`. Se debe probar cada endpoint crítico.
3. **Transacciones**: D1 soporta transacciones pero con límites; el wrapper `D1Transaction` usa `D1Connection` que delega en `D1Dialect`. Hay que verificar que `commit`/`rollback` realmente funcionen.
4. **`alembic` para migraciones**: D1 no soporta Alembic directamente. Las migraciones deben ejecutarse como SQL plano (`wrangler d1 execute --file=...`), no vía Alembic.

## Recomendación

**Conservar FastAPI en Python Workers** si se supera una prueba de compatibilidad que incluya:
- Lectura y escritura en D1 a través del driver custom.
- Autenticación (JWT) sin `bcrypt`/`python-jose`.
- Al menos un endpoint de cada grupo: auth, products, campaigns, workflows, analytics, payments, webhooks.

Si la prueba falla, migrar los endpoints a TypeScript (Cloudflare Functions) y documentar cómo se conserva la lógica de negocio (capa de servicios reimplementada en TS, reglas de dominio traducidas).

## Conclusión

La compatibilidad es **probable pero no demostrada**. Se requiere un prototipo aislado en una base de datos de pruebas antes de decidir la migración definitiva.
