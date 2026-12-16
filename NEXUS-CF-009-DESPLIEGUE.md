# NEXUS-CF-009-DESPLIEGUE

> Fase: auditoría y diseño. No se autoriza cambiar la URL pública ni activar pagos reales.

## Objetivo

Verificar que el pipeline publique correctamente tanto el frontend estático como el backend (FastAPI sobre Python Workers) en una única aplicación Cloudflare.

## Estado actual del pipeline

- `wrangler.toml` ya configura:
  - `[assets] directory = "dist"` — frontend estático.
  - `main = "workers_entry.py"` — backend Python Worker.
  - Bindings `DB` (D1), `RATE_LIMIT_KV` (KV), `AI` (Workers AI).
- `package.json` tiene `build = "tsc -b && vite build"`.
- `workers_entry.py` expone `Default = asgi.entrypoint(app)`.

## Lo que NO se considera suficiente

Que Vite compile (`vite build`) **no es suficiente**. El despliegue debe validarse desde la URL pública probando:

| Punto de validación | Qué comprobar |
|---------------------|---------------|
| Frontend | La aplicación React carga y renderiza sin errores de consola. |
| Health check | `GET /health` responde `200 OK`. |
| Health DB | `GET /health/db` responde conexión a D1. |
| Login | Autenticación de usuario funciona (JWT issuance y validation). |
| Registro | Creación de nuevo usuario persiste en D1. |
| Invitado | Acceso sin autenticación a rutas públicas. |
| Productos | Listado y detalle de productos leen de D1. |
| Campañas | CRUD de campañas funciona. |
| Workflows | Ejecución de flujos de automatización. |
| Analytics | Consultas de agregación devuelven datos. |
| Pagos (modo seguro) | Endpoints de Pey/CoDi responden; **sin transacciones reales**. |
| Webhooks | Endpoints de webhook reciben y responden. |
| Persistencia | Datos escritos en una sesión están disponibles en la siguiente. |

## Procedimiento de despliegue propuesto

1. Construir frontend: `npm run build` → `dist/`.
2. Subir worker y assets: `wrangler deploy` (o GitHub Actions equivalente).
3. Crear base de datos de pruebas en D1: `wrangler d1 create nexus-db-test`.
4. Ejecutar esquema en D1 de pruebas: `wrangler d1 execute nexus-db-test --file=scripts/d1_schema.sql`.
5. Configurar secretos en backend (ver `NEXUS-CF-009-SECRETOS` / sección 4 del plan original).
6. Ejecutar pruebas de validación desde la URL pública.
7. Presentar resultados para aprobación antes de cualquier cambio en producción.

## Conclusión

El despliegue debe validarse punto por punto desde la URL pública. No se considera suficiente que el código suba o que Vite compile.
