# NEXUS-CF-006 — Auditoría de Conectividad API, Autenticación y Modo Invitado

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Frontend publicado:** https://nexusecommerceia.ramrmac.workers.dev

---

## 1. Resumen del Problema

El frontend publicado intenta conectar a `http://localhost:8000/api/v1/auth/demo` en lugar de usar un backend remoto. El error CORS bloquea todas las llamadas a autenticación (login, registro, demo) desde el dominio público.

**Causa raíz:** El build de producción usa `.env` local con `VITE_API_BASE_URL=http://localhost:8000/api/v1` en lugar de la URL relativa `/api/v1` que permite el proxy de Cloudflare Worker.

---

## 2. Inventario de Referencias a Localhost

| Archivo | Línea | Referencia | Función | Estado |
|---------|-------|------------|---------|--------|
| `.env` | 2 | `VITE_API_BASE_URL=http://localhost:8000/api/v1` | Configuración desarrollo local | ⚠️ Usada en build producción |
| `.env.example` | 5 | `VITE_API_BASE_URL=http://localhost:8000/api/v1` | Plantilla ejemplo | ✅ Solo referencia |
| `.env.production` | 5 | `VITE_API_BASE_URL=/api/v1` | Configuración producción | ✅ Correcta |
| `src/pages/Login.tsx` | 13 | `import.meta.env.VITE_API_BASE_URL \| '/api/v1'` | Login/Registro/Demo | ✅ Fallback correcto |
| `src/services/apiClient.ts` | 10 | `import.meta.env.VITE_API_BASE_URL \| '/api/v1'` | Cliente HTTP centralizado | ✅ Fallback correcto |
| `backend/app/core/config.py` | 45 | `CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]` | CORS FastAPI | ⚠️ Solo desarrollo |
| `backend/app/core/config.py` | 67 | `OLLAMA_BASE_URL = "http://localhost:11434"` | Ollama local | ⚠️ Solo desarrollo |
| `vite.config.ts` | 10 | `proxy: '/api' -> 'http://localhost:8000'` | Proxy dev Vite | ✅ Solo dev server |

**Conclusión:** El código frontend ya soporta URLs relativas (`/api/v1`) mediante fallback. El problema es que el build de producción usa `.env` en lugar de `.env.production`.

---

## 3. Estado del Endpoint `/api/v1/auth/demo`

| Aspecto | Estado | Detalle |
|---------|--------|---------|
| Existe | ✅ | `POST /api/v1/auth/demo` en `backend/app/api/v1/endpoints/auth.py:175` |
| Método HTTP | ✅ | POST (coincide con frontend) |
| Respuesta | ✅ | `DemoUserResponse` con `access_token`, `user`, `is_demo: true` |
| Rate limit | ✅ | 10/minute via `@limiter.limit("10/minute")` |
| Permisos demo | ✅ | Usuario `VIEWER`, email `demo@nexus.local` |
| Restricciones escritura | ✅ | `require_not_demo()` bloquea POST/PUT/PATCH/DELETE |
| Identificación demo | ✅ | `is_demo: true` en respuesta, claim `is_demo` en JWT |

**Conclusión:** El endpoint está correctamente implementado y seguro.

---

## 4. Estado de Login y Registro

| Endpoint | Método | Rate Limit | Estado |
|----------|--------|------------|--------|
| `/api/v1/auth/login` | POST (form-urlencoded) | 5/minute | ✅ Implementado |
| `/api/v1/auth/register` | POST (JSON) | 3/minute | ✅ Implementado |
| `/api/v1/auth/me` | GET (Bearer) | Sin límite | ✅ Implementado |

**Autenticación:** OAuth2PasswordBearer + JWT HS256 (30 min expiración)

---

## 5. Configuración CORS Backend

**Actual (`backend/app/core/config.py:45`):**
```python
CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
```

**Problema:** No incluye `https://nexusecommerceia.ramrmac.workers.dev`

**Requerido para producción:**
```python
CORS_ORIGINS: List[str] = ["https://nexusecommerceia.ramrmac.workers.dev"]
```

---

## 6. Cloudflare Worker Proxy (`functions/api/[[path]].js`)

**Estado:** ✅ Implementado y funcional

**Funcionalidad:**
- Intercepta `/api/*` en Cloudflare Pages
- Reescribe `/api/*` → `BACKEND_URL/api/v1/*`
- Variable `BACKEND_URL` configurable via env (ej: `https://nexus-api.up.railway.app`)
- Maneja CORS, preflight OPTIONS, headers forwarding
- Timeout implícito 100s (límite Cloudflare)
- Error handling 502 si backend no responde

**Variables requeridas en Cloudflare Pages Dashboard:**
```bash
BACKEND_URL=https://nexus-api.up.railway.app  # URL real del backend desplegado
```

---

## 7. Backend Remoto - Estado Actual

| Componente | Estado | Acción Requerida |
|------------|--------|------------------|
| FastAPI + Uvicorn | ✅ Código listo | Desplegar en Railway/Fly.io/Cloud Run |
| PostgreSQL (asyncpg) | ✅ Código listo | Base de datos gestionada (Neon/Supabase/Railway PG) |
| SQLite actual | ⚠️ Solo local | Migración a PostgreSQL requerida |
| Ollama | ⚠️ Localhost | Desactivar o sidecar en despliegue |
| JWT Secret | ⚠️ Default inseguro | Generar `openssl rand -base64 32` |
| CORS Origins | ⚠️ Solo localhost | Actualizar a dominio frontend |
| PEY Webhooks | ⚠️ Localhost | Configurar `PEY_WEBHOOK_PUBLIC_URL` |

**Conclusión:** El backend **no está desplegado públicamente**. El código está listo pero requiere infraestructura.

---

## 8. Arquitectura de Conectividad Deseada

```
Usuario (navegador)
    │
    ▼
https://nexusecommerceia.ramrmac.workers.dev (Cloudflare Pages - Frontend estático)
    │
    ├── /login, /dashboard, /* → Frontend React (archivos estáticos)
    │
    └── /api/* → Cloudflare Worker (functions/api/[[path]].js)
                    │
                    ▼
            https://nexus-api.up.railway.app/api/v1/* (Backend FastAPI remoto)
                    │
                    ├── /auth/demo, /auth/login, /auth/register
                    ├── /dashboard/*, /products/*, etc.
                    │
                    ▼
            PostgreSQL (Neon/Supabase/Railway PG) + Redis (opcional)
```

---

## 9. Resumen de Acciones Requeridas

### Inmediatas (Frontend - Sin dependencias externas):
1. ✅ Build de producción con `VITE_API_BASE_URL=/api/v1` → **Y HECHO**
2. Deploy `dist/` a Cloudflare Pages

### Backend (Requieren decisión de infraestructura):
1. Desplegar backend en Railway/Fly.io/Cloud Run (costo cero disponible)
2. Configurar PostgreSQL gestionado (Neon/Supabase free tier)
3. Variables de entorno producción: `SECRET_KEY`, `CORS_ORIGINS`, `DATABASE_URL`, `PEY_*`
4. Configurar `BACKEND_URL` en Cloudflare Pages Functions

### Seguridad:
1. Generar `SECRET_KEY` segura (`openssl rand -base64 32`)
2. Actualizar `CORS_ORIGINS` a `["https://nexusecommerceia.ramrmac.workers.dev"]`
3. Verificar que no hay secretos en bundle frontend

---

## 10. Clasificación Actual

**BACKEND_REMOTO_PENDIENTE**

El frontend está listo para producción (build con URL relativa). El Worker proxy está implementado. Falta exclusivamente el backend desplegado públicamente y su configuración en Cloudflare Pages.