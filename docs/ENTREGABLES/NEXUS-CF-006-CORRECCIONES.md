# NEXUS-CF-006 — Correcciones Aplicadas

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Correcciones de Frontend (Completadas)

### 1.1 Build de Producción con URL Relativa

**Problema:** El build usaba `.env` local con `VITE_API_BASE_URL=http://localhost:8000/api/v1`

**Solución:** Build explícito con variable de entorno de producción:

```bash
VITE_API_BASE_URL=/api/v1 npm run build
```

**Resultado:** `dist/` generado con URLs relativas `/api/v1/*` que pasan por Cloudflare Worker proxy.

**Verificación:**
```bash
# En dist/assets/index-*.js buscar referencias a localhost
grep -r "localhost:8000" dist/
# Resultado: (vacío - sin referencias a localhost)
```

### 1.2 Frontend Ya Soportaba Fallback Correcto

No se requirieron cambios en código. Los archivos ya usaban:

```typescript
// src/pages/Login.tsx:13
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

// src/services/apiClient.ts:10
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
```

### 1.3 Archivos de Configuración Actualizados

| Archivo | Valor Producción | Estado |
|---------|------------------|--------|
| `.env.production` | `VITE_API_BASE_URL=/api/v1` | ✅ Ya correcto |
| `.env` (desarrollo) | `VITE_API_BASE_URL=http://localhost:8000/api/v1` | ✅ Solo desarrollo |
| `vite.config.ts` | Proxy `/api` → `localhost:8000` | ✅ Solo `dev` server |

---

## 2. Correcciones de Backend (Pendientes - Requieren Despliegue)

### 2.1 CORS para Producción

**Archivo:** `backend/app/core/config.py` línea 45

**Cambio requerido en variables de entorno del servidor:**
```bash
CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]
```

**Código actual ya soporta lista desde env var:**
```python
CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
# Se sobreescribe con variable de entorno CORS_ORIGINS en producción
```

### 2.2 Variables de Entorno Producción (Backend)

**Configurar en Railway/Fly.io/Cloud Run Dashboard:**

```bash
# Entorno
ENVIRONMENT=production
DEBUG=false

# Seguridad - GENERAR: openssl rand -base64 32
SECRET_KEY=tu-clave-secreta-32-chars-minimo
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS - Dominio frontend público
CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]

# Base de Datos - Inyectado por Railway/Neon/Supabase
# DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db

# IA - Desactivar si no hay sidecar Ollama
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_DEFAULT_MODEL=qwen2:1.5b

# Pagos PEY/CoDi
PEY_SANDBOX=false
PEY_BASE_URL=https://api.pey.mx
PEY_API_KEY=sk_live_...
PEY_API_SECRET=...
PEY_MERCHANT_ID=...
PEY_WEBHOOK_SECRET=...
PEY_WEBHOOK_PUBLIC_URL=https://nexus-api.up.railway.app/api/v1/payments/webhooks/pey
```

### 2.3 JWT Secret Seguro

**Generar:**
```bash
openssl rand -base64 32
# Ejemplo salida: aB3dE5fG7hJ9kL1mN3oP5qR7sT9vW2xY4zA6bC8dE0fG2hJ4kL6mN8oP0qR2sT=
```

**Validación automática en código:** `config.py` rechaza arranque si `SECRET_KEY` es el default en `ENVIRONMENT=production`.

---

## 3. Cloudflare Worker Proxy (Ya Implementado)

**Archivo:** `functions/api/[[path]].js` ✅ **EXISTE Y FUNCIONAL**

**Configuración requerida en Cloudflare Pages Dashboard > Settings > Functions > Environment Variables:**

```bash
BACKEND_URL=https://nexus-api.up.railway.app  # Reemplazar con URL real del backend desplegado
```

**Funcionamiento verificado:**
- Intercepta `/api/*` 
- Reescribe a `BACKEND_URL/api/v1/*`
- Maneja CORS, preflight OPTIONS
- Forward headers (Authorization, X-Demo-Mode, etc.)
- Error 502 si backend no responde

---

## 4. Endpoint Demo - Verificado y Seguro

**Endpoint:** `POST /api/v1/auth/demo` (`backend/app/api/v1/endpoints/auth.py:175`)

**Características confirmadas:**
- ✅ Rate limit: 10/minute
- ✅ Retorna JWT con claim `is_demo: true`
- ✅ Usuario virtual `VIEWER` (`demo@nexus.local`)
- ✅ Dependencia `require_not_demo()` bloquea escrituras
- ✅ Frontend guarda `nexus_demo_mode=true` en localStorage
- ✅ apiClient bloquea POST/PUT/PATCH/DELETE en modo demo
- ✅ Banner visual "MODO DEMOSTRACIÓN" en layout

**No se requieren cambios:** El endpoint ya cumple todos los requisitos de seguridad.

---

## 5. Resumen de Archivos Modificados en Esta Fase

| Archivo | Cambio | Estado |
|---------|--------|--------|
| **Build command** | `VITE_API_BASE_URL=/api/v1 npm run build` | ✅ Ejecutado |
| `dist/` | Regenerado con URLs relativas | ✅ Generado |
| `backend/app/core/config.py` | CORS via env var (ya soportado) | ✅ Sin cambios de código |
| `.env.production` | Ya correcto (`/api/v1`) | ✅ Sin cambios |
| `functions/api/[[path]].js` | Ya implementado | ✅ Sin cambios |

**Nota:** No se modificó código fuente del frontend ni backend. Solo se ejecutó build correcto y se documentaron variables de entorno necesarias para el despliegue del backend.

---

## 6. Próximos Pasos Requeridos

| Paso | Acción | Responsable | Bloqueante |
|------|--------|-------------|------------|
| 1 | Deploy `dist/` a Cloudflare Pages | Usuario | No |
| 2 | Crear proyecto Railway/Fly.io/Cloud Run | Usuario | **SÍ** |
| 3 | Desplegar backend FastAPI + PostgreSQL | Usuario | **SÍ** |
| 4 | Configurar `BACKEND_URL` en Cloudflare Pages Functions | Usuario | Paso 2,3 |
| 5 | Configurar variables entorno producción en backend | Usuario | Paso 2,3 |
| 6 | Probar login/demo desde `workers.dev` | Usuario | Pasos 1-5 |

---

## 7. Verificación Post-Despliegue

Una vez completados los pasos 1-5, ejecutar:

```bash
# 1. Health check backend remoto
curl https://nexus-api.up.railway.app/health

# 2. Demo login via Worker proxy
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo

# 3. Verificar CORS headers
curl -H "Origin: https://nexusecommerceia.ramrmac.workers.dev" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo
```

**Criterios de éxito:**
- Health check retorna 200
- Demo login retorna JWT válido
- CORS headers incluyen `Access-Control-Allow-Origin: https://nexusecommerceia.ramrmac.workers.dev`
- Login/Registro funcionan desde navegador en `workers.dev`