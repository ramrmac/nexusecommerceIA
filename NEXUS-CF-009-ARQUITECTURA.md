# NEXUS-CF-009-ARQUITECTURA

> Fase: auditoría y diseño. No se autoriza migración de producción, eliminación de SQLite, eliminación de FastAPI, cambio de URL pública, pagos reales ni facturación.

## Decisión de arquitectura

**Un único repositorio GitHub y una única aplicación pública en Cloudflare.**

### Frontend
- React + TypeScript + Vite (ya presente en `/src`).
- Desplegado como assets estáticos de Cloudflare Pages / Workers Static Assets (directorio `dist`, binding `ASSETS` en `wrangler.toml`).
- No contiene secretos. Las variables `VITE_*` solo para configuración pública no sensible.

### Backend
- **Se conserva FastAPI** ejecutándose sobre Cloudflare Python Workers mediante el adaptador ASGI oficial (`workers.asgi.entrypoint`).
- **No se ejecuta Uvicorn ni Docker convencional** dentro de Workers. El `requirements.txt` ya excluye `uvicorn`, `bcrypt`, `python-jose`, `passlib`, `greenlet`, `slowapi`.
- Los endpoints existentes se mantienen en Python; **no se migran a TypeScript** a menos que una prueba de compatibilidad en Workers lo exija. Si en el futuro se decide migrar, la lógica de negocio (servicios, repositorios, modelos de dominio) se conserva reimplementando solo la capa de transporte (rutas FastAPI → controladores TypeScript) y reutilizando las reglas de negocio ya probadas.

### Comunicación
- El frontend llama al backend a través de la misma URL pública (mismo origen o subruta `/api/v1`), sin backend separado en otro proveedor.

### Archivos relevantes ya presentes
- `wrangler.toml`: bindings `DB` (D1), `RATE_LIMIT_KV` (KV), `AI` (Workers AI), assets desde `dist`.
- `workers_entry.py`: punto de entrada ASGI de Cloudflare Workers.
- `backend/app/main.py`: fábrica de la app FastAPI con bindings inyectados.

### Riesgos conocidos (a validar en prototipo)
- Python Workers es un entorno restringido; no todas las librerías de Python funcionan. Hay que verificar que `fastapi`, `sqlalchemy`, `pydantic-settings`, `httpx` y el driver D1 custom corran sin fallas.
- El driver D1 custom (`database_d1.py`) imita una engine SQLAlchemy async pero no es una engine real; hay que confirmar que los modelos y consultas existentes funcionan sobre él.

## Conclusión

La arquitectura propuesta es viable con las correcciones señaladas en los demás entregables. Se recomienda prototipar en una base de datos de pruebas antes de cualquier cambio en producción.
