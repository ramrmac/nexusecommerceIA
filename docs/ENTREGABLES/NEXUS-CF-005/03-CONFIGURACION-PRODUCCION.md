# NEXUS-CF-005 — Fase 4, 6, 7: Configuración Producción, Frontend y Pruebas

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Configuración de Producción - Backend

### 1.1 Variables de Entorno Obligatorias (Railway Dashboard)

```bash
# ─────────────────────────────────────────────────────────────
# ENTORNO
# ─────────────────────────────────────────────────────────────
ENVIRONMENT=production
DEBUG=false

# ─────────────────────────────────────────────────────────────
# SEGURIDAD - GENERAR CON: openssl rand -base64 32
# ─────────────────────────────────────────────────────────────
SECRET_KEY=tu-clave-secreta-de-al-menos-32-caracteres-aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ─────────────────────────────────────────────────────────────
# CORS - DOMINIO FRONTEND PÚBLICO
# ─────────────────────────────────────────────────────────────
CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]

# ─────────────────────────────────────────────────────────────
# BASE DE DATOS - RAILWAY POSTGRESQL (AUTO-INYECTADA)
# ─────────────────────────────────────────────────────────────
# Railway inyecta automáticamente:
# DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
# No configurar manualmente - usar la variable inyectada

# ─────────────────────────────────────────────────────────────
# IA - OLLAMA (OPCIONAL - DESACTIVAR SI NO HAY RAM)
# ─────────────────────────────────────────────────────────────
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_DEFAULT_MODEL=qwen2:1.5b

# ─────────────────────────────────────────────────────────────
# PAGOS PEY/CoDi - PRODUCCIÓN
# ─────────────────────────────────────────────────────────────
PEY_SANDBOX=false
PEY_BASE_URL=https://api.pey.mx
PEY_API_KEY=sk_live_...
PEY_API_SECRET=...
PEY_MERCHANT_ID=...
PEY_WEBHOOK_SECRET=...
PEY_WEBHOOK_PUBLIC_URL=https://nexus-api.up.railway.app/api/v1/payments/webhooks/pey

# ─────────────────────────────────────────────────────────────
# REDES AFILIADAS (OPCIONAL)
# ─────────────────────────────────────────────────────────────
AWIN_API_TOKEN=
AWIN_PUBLISHER_ID=
AMAZON_ASSOCIATES_TAG=
AMAZON_ACCESS_KEY=
AMAZON_SECRET_KEY=

# ─────────────────────────────────────────────────────────────
# WHATSAPP (OPCIONAL)
# ─────────────────────────────────────────────────────────────
WHATSAPP_API_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_VERIFY_TOKEN=
```

### 1.2 Cambios en `backend/app/core/config.py`

```python
# MODIFICACIONES REQUERIDAS PARA PRODUCCIÓN

class Settings(BaseSettings):
    # ... existing fields ...
    
    # CORS - Permitir lista desde env var (JSON array)
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:5173", "http://127.0.0.1:5173"],
        description="Orígenes CORS permitidos (JSON array)"
    )
    
    # DATABASE_URL - Sin default para forzar configuración en producción
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./nexus.db",
        description="URL de base de datos (PostgreSQL en producción)"
    )
    
    # Validación más estricta
    @model_validator(mode="after")
    def _validate_production_secrets(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            default_secret = "dev-secret-key-change-in-production"
            if self.SECRET_KEY == default_secret:
                raise ValueError("SECRET_KEY inseguro en producción")
            if not self.CORS_ORIGINS or self.CORS_ORIGINS == ["http://localhost:5173", "http://127.0.0.1:5173"]:
                raise ValueError("CORS_ORIGINS debe configurarse en producción")
            if self.DATABASE_URL.startswith("sqlite"):
                raise ValueError("SQLite no permitido en producción. Usar PostgreSQL")
        return self
```

### 1.3 Health Checks Robustos

```python
# backend/app/api/v1/endpoints/health.py - MEJORADO

@router.get("/health/ready", tags=["Health"])
async def readiness_check(db: AsyncSession = Depends(get_db)):
    """Readiness check - Verifica dependencias críticas."""
    checks = {}
    all_healthy = True
    
    # Database (crítico)
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = {"status": "ok", "latency_ms": 0}
    except Exception as e:
        checks["database"] = {"status": "error", "error": str(e)}
        all_healthy = False
    
    # Ollama (no crítico - degradado)
    try:
        ollama_ok = await ollama_client.is_available()
        checks["ollama"] = {"status": "ok" if ollama_ok else "degraded"}
        if not ollama_ok:
            checks["ollama"]["warning"] = "IA no disponible - funcionalidad limitada"
    except Exception as e:
        checks["ollama"] = {"status": "degraded", "error": str(e)}
    
    # PEY (no crítico)
    try:
        # Quick ping a PEY si configurado
        checks["pey"] = {"status": "configured" if settings.PEY_API_KEY else "not_configured"}
    except Exception:
        checks["pey"] = {"status": "unknown"}
    
    status_code = 200 if all_healthy else 503
    return JSONResponse(
        status_code=status_code,
        content={
            "ready": all_healthy,
            "checks": checks,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@router.get("/health/live", tags=["Health"])
async def liveness_check():
    """Liveness check - Solo proceso vivo."""
    return {"alive": True, "timestamp": datetime.utcnow().isoformat()}
```

---

## 2. Configuración Frontend - Producción

### 2.1 `.env.production` (Build-time)

```bash
# ─────────────────────────────────────────────────────────────
# API - URL RELATIVA (Proxy via Cloudflare Workers/Pages)
# ─────────────────────────────────────────────────────────────
VITE_API_BASE_URL=/api/v1

# ─────────────────────────────────────────────────────────────
# FEATURE FLAGS
# ─────────────────────────────────────────────────────────────
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true
```

### 2.2 Modificaciones en `src/services/apiClient.ts`

```typescript
// CAMBIO: URL relativa para que funcione con proxy Cloudflare
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

// ELIMINAR cualquier referencia a localhost
// ANTES: const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
// DESPUÉS: const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
```

### 2.3 Modificaciones en `src/pages/Login.tsx`

```typescript
// CAMBIO: Usar API_BASE_URL relativa
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

// ANTES: const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
// El performLogin ya usa formData.append que funciona con URL relativa
```

### 2.4 `vite.config.ts` - Build Producción

```typescript
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false, // No sourcemaps en producción
    minify: 'esbuild',
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          charts: ['recharts'],
          ui: ['lucide-react', 'clsx', 'tailwind-merge'],
        },
      },
    },
    chunkSizeWarningLimit: 1000,
  },
  // Base path para Cloudflare Pages (si usa subpath)
  // base: '/',
})
```

### 2.5 Cloudflare Pages - Configuración Deploy

**Build Command:** `npm run build`  
**Output Directory:** `dist`  
**Root Directory:** `/` (raíz repo)

**Environment Variables (Pages Dashboard):**
```bash
VITE_API_BASE_URL=/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true
```

**Functions (Worker) para Proxy API:**

```javascript
// functions/api/[[path]].js
export async function onRequest(context) {
  const { request, env, next } = context;
  
  // Backend URL desde env variable
  const BACKEND_URL = env.BACKEND_URL || 'https://nexus-api.up.railway.app';
  
  const url = new URL(request.url);
  // Reescribir /api/* → backend/api/v1/*
  const targetUrl = `${BACKEND_URL}/api/v1${url.pathname.replace('/api', '')}${url.search}`;
  
  // Forward request
  const response = await fetch(targetUrl, {
    method: request.method,
    headers: {
      ...Object.fromEntries(request.headers),
      'Host': new URL(BACKEND_URL).host,
    },
    body: request.method !== 'GET' && request.method !== 'HEAD' ? await request.arrayBuffer() : undefined,
    redirect: 'manual',
  });
  
  // CORS headers para frontend
  const responseHeaders = new Headers(response.headers);
  responseHeaders.set('Access-Control-Allow-Origin', 'https://nexusecommerceia.ramrmac.workers.dev');
  responseHeaders.set('Access-Control-Allow-Credentials', 'true');
  responseHeaders.set('Access-Control-Allow-Methods', 'GET,POST,PUT,PATCH,DELETE,OPTIONS');
  responseHeaders.set('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-Requested-With');
  
  // Handle preflight
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: responseHeaders });
  }
  
  return new Response(response.body, {
    status: response.status,
    headers: responseHeaders,
  });
}
```

**Variables Worker (Pages Dashboard):**
```bash
BACKEND_URL=https://nexus-api.up.railway.app
```

---

## 3. CORS - Configuración Completa

### Backend (FastAPI)

```python
# backend/app/main.py - CORS MIDDLEWARE
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # ["https://nexusecommerceia.ramrmac.workers.dev"]
    allow_credentials=True,  # IMPORTANTE: para cookies/JWT
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
    max_age=3600,  # Cache preflight 1 hora
)
```

### Cloudflare Worker (Proxy)

```javascript
// En functions/api/[[path]].js - Headers CORS
responseHeaders.set('Access-Control-Allow-Origin', 'https://nexusecommerceia.ramrmac.workers.dev');
responseHeaders.set('Access-Control-Allow-Credentials', 'true');
responseHeaders.set('Access-Control-Allow-Methods', 'GET,POST,PUT,PATCH,DELETE,OPTIONS');
responseHeaders.set('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-Requested-With,X-Request-ID');
```

---

## 4. Seguridad - Checklist Producción

| Ítem | Configuración | Verificación |
|------|---------------|--------------|
| **SECRET_KEY** | 32+ chars aleatorio | `openssl rand -base64 32` |
| **JWT Algorithm** | HS256 (o RS256) | Configurado |
| **Token Expiry** | 30 min (access) | Configurado |
| **Refresh Token** | No implementado | Pendiente |
| **Password Hash** | bcrypt (cost 12) | passlib default |
| **CORS Origins** | Solo dominio frontend | `CORS_ORIGINS` |
| **CORS Credentials** | `true` | Configurado |
| **HTTPS** | Obligatorio | Cloudflare + Railway |
| **Security Headers** | Via Nginx/Caddy | `X-Frame-Options`, `CSP`, etc. |
| **Rate Limiting** | No implementado | Pendiente (slowapi) |
| **Input Validation** | Pydantic models | ✅ FastAPI |
| **SQL Injection** | SQLAlchemy ORM | ✅ Parameterized |
| **Secrets en .env** | Solo Railway dashboard | No en repo |
| **Logs sin secretos** | Configurado | ✅ No loggea passwords |

### Generar SECRET_KEY

```bash
# Opción 1: OpenSSL
openssl rand -base64 32

# Opción 2: Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Opción 3: Node
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

---

## 5. Base de Datos - Migración y Persistencia

### 5.1 Migración SQLite → PostgreSQL

```bash
# 1. Exportar datos SQLite (si hay datos importantes)
# En backend local:
python -c "
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.database import Base
from app.models import *  # Import all models

async def dump():
    engine = create_async_engine('sqlite+aiosqlite:///./nexus.db')
    async with engine.begin() as conn:
        # Usar alembic o SQLAlchemy para exportar
        pass
asyncio.run(dump())
"

# 2. En Railway - Ejecutar migraciones automáticamente al deploy
# Agregar a Dockerfile.backend CMD:
# CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2"]
```

### 5.2 `alembic.ini` Configuración

```ini
[alembic]
script_location = migrations
sqlalchemy.url = postgresql+asyncpg://nexus:nexus@db:5432/nexus

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

### 5.3 `migrations/env.py` - Async Support

```python
# migrations/env.py - MODIFICAR PARA ASYNC
import asyncio
from logging.config import fileConfig
from sqlalchemy.ext.asyncio import create_async_engine
from alembic import context

# ... existing imports ...

# Use async engine
def run_migrations_online() -> None:
    connectable = create_async_engine(
        config.get_main_option("sqlalchemy.url"),
        poolclass=pool.NullPool,
    )

    async def run_async_migrations():
        async with connectable.connect() as connection:
            await connection.run_sync(do_run_migrations)

    asyncio.run(run_async_migrations())

def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

---

## 6. Rate Limiting (Opcional - Recomendado)

### 6.1 Agregar `slowapi` a `pyproject.toml`

```toml
dependencies = [
    # ... existing ...
    "slowapi (>=0.1.9,<0.2.0)",
]
```

### 6.2 Integrar en `backend/app/main.py`

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Aplicar a endpoints críticos
@app.post("/api/v1/auth/login")
@limiter.limit("5/minute")
async def login(...):
    ...

@app.post("/api/v1/auth/register")
@limiter.limit("3/minute")
async def register(...):
    ...
```

---

## 7. Backups y Recuperación

### 7.1 Railway PostgreSQL - Backups Automáticos

- **Point-in-time recovery:** 7 días (incluido free tier)
- **Manual backup:** `pg_dump` via Railway CLI
- **Restore:** Dashboard → Database → Restore

### 7.2 Script Backup Manual

```bash
#!/bin/bash
# backup.sh - Ejecutar via cron en VPS o GitHub Action

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="nexus_backup_${TIMESTAMP}.sql"

# Railway CLI
railway run pg_dump $DATABASE_URL > backups/${BACKUP_FILE}

# Comprimir
gzip backups/${BACKUP_FILE}

# Subir a storage (S3, GCS, etc.) - opcional
# aws s3 cp backups/${BACKUP_FILE}.gz s3://mi-bucket/backups/
```

---

## 8. Monitoreo y Logs

### 8.1 Logs Estructurados (JSON)

```python
# backend/app/main.py - Logging JSON para producción
import json
import logging
from pythonjsonlogger import jsonlogger

if settings.ENVIRONMENT == "production":
    logHandler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter(
        '%(timestamp)s %(level)s %(name)s %(message)s',
        timestamp=True
    )
    logHandler.setFormatter(formatter)
    rootLogger = logging.getLogger()
    rootLogger.handlers = [logHandler]
    rootLogger.setLevel(logging.INFO)
```

### 8.2 Métricas Clave a Monitorear

| Métrica | Alerta | Herramienta |
|---------|--------|-------------|
| CPU > 80% | Warning | Railway Dashboard |
| RAM > 85% | Critical | Railway Dashboard |
| DB connections > 80% | Warning | Railway/pg_stat_activity |
| Error rate > 1% | Critical | Logs / Sentry |
| Latency P95 > 2s | Warning | Logs / APM |
| Disk usage > 80% | Critical | Railway Dashboard |

---

## 9. Checklist Pre-Deploy

### Backend
- [ ] `SECRET_KEY` generado y configurado en Railway
- [ ] `CORS_ORIGINS` = `["https://nexusecommerceia.ramrmac.workers.dev"]`
- [ ] `ENVIRONMENT=production`, `DEBUG=false`
- [ ] `DATABASE_URL` apunta a PostgreSQL (inyectado por Railway)
- [ ] `PEY_SANDBOX=false` + credenciales producción
- [ ] `PEY_WEBHOOK_PUBLIC_URL` = URL pública backend + `/api/v1/payments/webhooks/pey`
- [ ] Migraciones Alembic funcionan (`alembic upgrade head`)
- [ ] Health checks `/health/ready` y `/health/live` responden
- [ ] Rate limiting en auth endpoints
- [ ] Logs JSON configurados

### Frontend
- [ ] `VITE_API_BASE_URL=/api/v1` en Cloudflare Pages env vars
- [ ] Build `npm run build` exitoso (0 errores TS)
- [ ] `dist/` generado correctamente
- [ ] Cloudflare Pages deploy automático desde GitHub
- [ ] Worker proxy `/api/*` configurado y funcionando
- [ ] `BACKEND_URL` variable en Worker = URL Railway backend

### Integración
- [ ] Login desde `https://nexusecommerceia.ramrmac.workers.dev` funciona
- [ ] Registro funciona
- [ ] Dashboard carga datos reales
- [ ] CORS headers correctos en Network tab
- [ ] JWT almacenado en localStorage
- [ ] Refresh/navigation mantiene sesión
- [ ] Logout limpia localStorage y redirige a login

---

## 10. Rollback Plan

| Escenario | Acción | Tiempo |
|-----------|--------|--------|
| Deploy backend falla | `railway rollback` o redeploy commit anterior | < 2 min |
| DB migration falla | `alembic downgrade -1` + redeploy | < 5 min |
| Frontend build falla | Revert commit + Pages auto-deploy | < 3 min |
| CORS roto | Corregir `CORS_ORIGINS` en Railway + redeploy | < 2 min |
| PEY webhook falla | Verificar `PEY_WEBHOOK_PUBLIC_URL` + logs | < 10 min |

---