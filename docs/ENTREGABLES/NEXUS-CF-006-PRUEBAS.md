# NEXUS-CF-006 — Pruebas y Validación

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Pruebas de Build Local (Completadas)

### 1.1 Build de Producción

```bash
VITE_API_BASE_URL=/api/v1 npm run build
```

**Resultado:** ✅ EXITOSO
- `dist/index.html` - 614 bytes
- `dist/assets/index-*.css` - 50.81 kB (gzip: 8.59 kB)
- `dist/assets/index-*.js` - 890.09 kB (gzip: 260.31 kB)
- **0 errores TypeScript** (`npx tsc -b --pretty false`)
- **0 referencias a localhost:8000** en bundle generado

### 1.2 Verificación de URLs en Bundle

```bash
grep -r "localhost:8000" dist/
# Resultado: (sin coincidencias)

grep -r "/api/v1" dist/assets/index-*.js | head -5
# Resultado: Múltiples coincidencias - URLs relativas correctas
```

---

## 2. Pruebas de Configuración (Verificadas)

### 2.1 Frontend - Cliente HTTP Centralizado

**Archivo:** `src/services/apiClient.ts`

| Función | Estado | Detalle |
|---------|--------|---------|
| Base URL relativa | ✅ | `import.meta.env.VITE_API_BASE_URL \|\| '/api/v1'` |
| Interceptor JWT | ✅ | Bearer token desde localStorage |
| Header `X-Demo-Mode` | ✅ | Se envía en modo demo |
| Bloqueo escrituras demo | ✅ | Lanza error en POST/PUT/PATCH/DELETE |
| Manejo 401 | ✅ | Redirect a /login |

### 2.2 Login Page - Modo Demo

**Archivo:** `src/pages/Login.tsx`

| Función | Estado | Detalle |
|---------|--------|---------|
| Botón "Explorar como invitado" | ✅ | Variante secondary, fullWidth |
| POST /auth/demo | ✅ | Usa `API_BASE_URL` relativa |
| Guarda token + flag demo | ✅ | `nexus_auth_token` + `nexus_demo_mode` |
| Manejo errores | ✅ | Muestra mensaje en UI |

### 2.3 Layout - Indicadores Demo

**Archivo:** `src/layouts/MainLayout.tsx`

| Elemento | Estado | Detalle |
|----------|--------|---------|
| Badge "MODO DEMO" en header | ✅ | Solo si `nexus_demo_mode=true` |
| Profile "Usuario Demo / Solo lectura" | ✅ | Datos diferenciados |
| Banner flotante persistente | ✅ | "MODO DEMOSTRACIÓN" + botón "Volver al login" |
| Limpieza al salir | ✅ | Borra `nexus_demo_mode` y `nexus_auth_token` |

---

## 3. Pruebas de Backend (Código Verificado - Pendiente Despliegue)

### 3.1 Endpoints Autenticación

| Endpoint | Método | Rate Limit | Validación |
|----------|--------|------------|------------|
| `/auth/demo` | POST | 10/min | ✅ JWT + is_demo=true |
| `/auth/login` | POST | 5/min | ✅ OAuth2 form + JWT |
| `/auth/register` | POST | 3/min | ✅ Validación email único |
| `/auth/me` | GET | - | ✅ Bearer token requerido |

### 3.2 Seguridad Demo

| Control | Implementación | Estado |
|---------|----------------|--------|
| Usuario virtual | `VIEWER`, `demo@nexus.local` | ✅ |
| Claim JWT `is_demo` | `create_access_token({"is_demo": true})` | ✅ |
| Bloqueo escrituras | `require_not_demo()` dependency | ✅ |
| Frontend bloqueo | `apiClient` lanza error en modo demo | ✅ |

### 3.3 CORS y Rate Limiting

| Configuración | Estado | Detalle |
|---------------|--------|---------|
| Rate limiter global | ✅ | `slowapi` + `limiter` en `app.state` |
| CORS via env var | ✅ | `CORS_ORIGINS` configurable |
| Validación producción | ✅ | Rechaza SECRET_KEY default en prod |

---

## 4. Pruebas de Cloudflare Worker Proxy (Código Verificado)

**Archivo:** `functions/api/[[path]].js`

| Función | Estado | Detalle |
|---------|--------|---------|
| Intercepta `/api/*` | ✅ | Cloudflare Pages Function |
| Rewrite path | ✅ | `/api/*` → `BACKEND_URL/api/v1/*` |
| Forward headers | ✅ | Authorization, X-Demo-Mode, etc. |
| CORS headers | ✅ | `Access-Control-Allow-Origin: workers.dev` |
| Preflight OPTIONS | ✅ | Retorna 204 con headers CORS |
| Error handling | ✅ | 502 si backend unreachable |
| Body forwarding | ✅ | POST/PUT/PATCH/DELETE |

---

## 5. Matriz de Pruebas End-to-End (Pendientes - Requieren Backend Desplegado)

| # | Prueba | Comando/Acción | Criterio Éxito | Estado |
|---|--------|----------------|----------------|--------|
| 1 | Health check backend | `curl BACKEND_URL/health` | 200 + JSON status healthy | ⏳ Pendiente |
| 2 | Demo login via Worker | `curl -X POST WORKERS_URL/api/v1/auth/demo` | 200 + access_token JWT | ⏳ Pendiente |
| 3 | CORS headers | `curl -X OPTIONS ...` | `Access-Control-Allow-Origin: workers.dev` | ⏳ Pendiente |
| 4 | Login real | Navegador → workers.dev/login | Redirect a dashboard + JWT | ⏳ Pendiente |
| 5 | Registro real | Navegador → workers.dev/login → Registrarse | Usuario creado + auto-login | ⏳ Pendiente |
| 5 | Modo invitado | Navegador → "Explorar como invitado" | Dashboard + badge MODO DEMO | ⏳ Pendiente |
| 6 | Bloqueo escrituras demo | Intentar crear cobro en demo | Error 403 / "Operación no permitida" | ⏳ Pendiente |
| 7 | Navegación módulos | Dashboard, Products, Analytics | Datos cargan sin errores | ⏳ Pendiente |
| 8 | Persistencia sesión | Recargar dashboard | Mantiene sesión (JWT válido) | ⏳ Pendiente |
| 9 | Logout demo | Botón "Volver al login" | Redirige a /login, limpia localStorage | ⏳ Pendiente |
| 10 | Backend desconectado | Apagar backend → probar Workers | Error 502 amigable | ⏳ Pendiente |

---

## 6. Comandos de Verificación Rápida

### Build y Verificación Local

```bash
# Build producción
VITE_API_BASE_URL=/api/v1 npm run build

# Verificar sin localhost
grep -r "localhost:8000" dist/ && echo "❌ ENCONTRADO" || echo "✅ LIMPIO"

# Verificar TypeScript
npx tsc -b --pretty false && echo "✅ TS OK" || echo "❌ TS ERRORS"
```

### Verificación Backend (Local)

```bash
cd backend
python -c "
from app.main import app
from app.api.v1.endpoints.auth import router, demo_login, login, register, require_not_demo
print('✅ Imports OK')
print('✅ Limiter:', app.state.limiter)
"
```

### Verificación Worker Proxy (Código)

```bash
# Verificar que existe
ls -la functions/api/[[path]].js

# Verificar configuración
grep "BACKEND_URL" functions/api/[[path]].js
grep "Access-Control-Allow-Origin" functions/api/[[path]].js
```

---

## 7. Evidencias de Pruebas Realizadas

| Prueba | Comando | Resultado | Timestamp |
|--------|---------|-----------|-----------|
| TypeScript Check | `npx tsc -b --pretty false` | ✅ 0 errores | 2026-12-17 |
| Build Producción | `VITE_API_BASE_URL=/api/v1 npm run build` | ✅ dist/ generado | 2026-12-17 |
| Verificación localhost | `grep -r "localhost:8000" dist/` | ✅ Sin coincidencias | 2026-12-17 |
| Backend Imports | `python -c "from app.main import app..."` | ✅ Imports OK | 2026-12-17 |
| Worker Proxy existe | `ls functions/api/[[path]].js` | ✅ Archivo presente | 2026-12-17 |

---

## 8. Pruebas No Ejecutadas (Requieren Infraestructura)

| Prueba | Razón | Acción Requerida |
|--------|-------|------------------|
| Health check backend remoto | Backend no desplegado | Desplegar en Railway/Fly.io |
| Demo login via Workers.dev | Worker no configurado con BACKEND_URL | Configurar en Cloudflare Pages |
| Login/Registro real | Backend no público | Desplegar backend + configurar CORS |
| Navegación módulos | Sin datos en BD remota | Ejecutar migraciones + seed |
| CORS headers | Backend no accesible | Verificar tras despliegue |

---

## 9. Clasificación de Validación Actual

**VALIDACION_PUBLICA_PARCIAL**

- ✅ Build frontend correcto (URLs relativas)
- ✅ Código frontend preparado para proxy Worker
- ✅ Endpoints backend implementados y seguros
- ✅ Worker proxy implementado
- ⏳ **FALTA:** Backend desplegado públicamente
- ⏳ **FALTA:** Worker configurado con BACKEND_URL real
- ⏳ **FALTA:** Pruebas end-to-end desde navegador externo

---

## 10. Próxima Prueba Crítica

Una vez desplegado el backend y configurado `BACKEND_URL` en Cloudflare Pages:

```bash
# 1. Verificar health
curl https://nexus-api.up.railway.app/health

# 2. Verificar demo login via proxy
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo \
  -H "Content-Type: application/json"

# 3. Verificar CORS
curl -X OPTIONS https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo \
  -H "Origin: https://nexusecommerceia.ramrmac.workers.dev" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type" -v
```

**Criterios de éxito para VALIDACION_PUBLICA_COMPLETA:**
- [ ] Health check 200
- [ ] Demo login retorna JWT válido
- [ ] CORS headers correctos
- [ ] Login/Registro funcionan en navegador
- [ ] Modo invitado funcional con restricciones