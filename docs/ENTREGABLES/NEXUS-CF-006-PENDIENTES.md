# NEXUS-CF-006 — Pendientes y Limitaciones

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Estado General:** VALIDACION_PUBLICA_PARCIAL

---

## 1. Pendientes Críticos (Bloquean Validación Completa)

### 1.1 Despliegue de Backend Remoto ⚠️ BLOQUEANTE

| Acción | Detalle | Estimación | Costo |
|--------|---------|------------|-------|
| Crear cuenta Railway/Fly.io/Cloud Run | Registro gratuito | 10 min | $0 |
| Nuevo proyecto + conectar GitHub | Auto-deploy en push | 5 min | $0 |
| Añadir PostgreSQL | Railway: "Add PostgreSQL" / Neon: "Create Project" | 5 min | $0 (free tier) |
| Configurar variables entorno | Dashboard → Variables | 10 min | $0 |
| Deploy y verificar health | `curl /health` | 5 min | $0 |

**Tiempo total estimado:** 35 minutos  
**Costo:** $0 (free tiers disponibles)

### 1.2 Configuración Cloudflare Pages Functions ⚠️ BLOQUEANTE

**En Cloudflare Pages Dashboard > Settings > Functions > Environment Variables:**

```bash
BACKEND_URL=https://nexus-api.up.railway.app  # Reemplazar con URL real
```

**Verificación:**
```bash
curl https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo
# Debe retornar 200 + JWT (no error CORS, no 502)
```

### 1.3 Variables de Entorno Backend Producción ⚠️ BLOQUEANTE

**Configurar en Railway/Fly.io/Cloud Run Dashboard:**

| Variable | Valor | Generación |
|----------|-------|------------|
| `ENVIRONMENT` | `production` | - |
| `DEBUG` | `false` | - |
| `SECRET_KEY` | `openssl rand -base64 32` | **Generar nuevo** |
| `CORS_ORIGINS` | `["https://nexusecommerceia.ramrmac.workers.dev"]` | - |
| `DATABASE_URL` | Auto-inyectado por Railway/Neon | - |
| `PEY_SANDBOX` | `false` | Solo si credenciales live |
| `PEY_API_KEY` | `sk_live_...` | De cuenta PEY |
| `PEY_WEBHOOK_PUBLIC_URL` | `https://nexus-api.up.railway.app/api/v1/payments/webhooks/pey` | - |

---

## 2. Pendientes Menores (Post-Validación)

### 2.1 Base de Datos - Migración SQLite → PostgreSQL

**Estado actual:** SQLite local (`backend/nexus.db` - 651 MB)

**Acción:** Ejecutar migraciones en PostgreSQL remoto:
```bash
# En contenedor backend desplegado
alembic upgrade head
```

**Verificación:**
```bash
curl https://nexus-api.up.railway.app/health/db
# Debe retornar: {"status": "healthy", "database": "connected"}
```

### 2.2 Seed de Datos Demo

**Para que los jueces vean datos reales:**
- Ejecutar script de seed con datos de demostración
- Incluir: usuarios, productos, transacciones, leads, workflows

### 2.3 Ollama (Opcional)

**Si se requiere IA en demo:**
- Añadir sidecar Ollama en docker-compose.prod.yml
- Modelo ligero: `qwen2:1.5b` (~1.5GB RAM)
- Configurar `OLLAMA_BASE_URL=http://ollama:11434`

**Si no se requiere:** Desactivar en frontend (`VITE_ENABLE_CHAT=false`) y backend.

---

## 3. Limitaciones Conocidas

### 3.1 Free Tier Limitations

| Proveedor | Límite | Impacto |
|-----------|--------|---------|
| Railway | $5 crédito/mes ≈ 720h container | Suficiente para demo 24/7 |
| Railway PostgreSQL | 1 GB storage | Suficiente para demo |
| Neon | 0.5 GB storage, 100h compute/mes | Suficiente para demo |
| Fly.io | 3 apps gratis, 256MB RAM | Requiere tarjeta, no hiberna |
| Cloudflare Pages | Builds ilimitados, 500K req/mes | Sin límite práctico |
| Cloudflare Workers | 100K req/día | Suficiente para demo |

### 3.2 Latencia

| Ruta | Latencia estimada | Nota |
|-------|-------------------|------|
| Usuario → Cloudflare Pages | ~50-150ms | Edge global |
| Cloudflare Pages → Railway (US) | ~100-200ms | Cross-region |
| **Total por request API** | **~150-350ms** | Aceptable para demo |

### 3.3 Cold Starts

| Servicio | Cold Start | Mitigación |
|----------|------------|------------|
| Cloudflare Pages | ~0ms (estático) | N/A |
| Cloudflare Worker | ~0-50ms | V8 isolates |
| Railway (hibernado) | ~5-15s | Ping periódico / always-on |
| Neon (scale to zero) | ~1-2s | Connection pooling |

---

## 4. Riesgos de Seguridad

### 4.1 Resueltos en Esta Fase

| Riesgo | Mitigación |
|--------|------------|
| JWT secret default | Validación automática en `config.py` rechaza arranque en prod |
| CORS wildcard | `CORS_ORIGINS` configurable via env, solo dominio frontend |
| Demo bypass auth | `require_not_demo()` bloquea escrituras; frontend bloquea localmente |
| Secrets en bundle | Solo variables `VITE_*` en frontend; backend secrets solo en server |

### 4.2 Pendientes de Revisión Post-Deploy

| Riesgo | Acción |
|--------|--------|
| Rate limiting suficiente | Verificar `slowapi` limits en producción |
| Logs sin secretos | Confirmar configuración logging JSON |
| HTTPS end-to-end | Cloudflare + Railway auto-TLS |
| PEY webhook security | Verificar `PEY_WEBHOOK_SECRET` validación |

---

## 5. Decisiones Pendientes del Usuario

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Proveedor backend** | Railway / Fly.io / Cloud Run / VPS | **Railway** (más simple, free tier real, PostgreSQL incluido) |
| **Base de datos** | Railway PG / Neon / Supabase / Self-hosted | **Neon** (serverless, branch preview, free tier) o Railway PG (integrado) |
| **Ollama en demo** | Activar sidecar / Desactivar / API externa (HF) | **Desactivar** para demo (ahorra RAM, simplifica) |
| **Dominio personalizado** | Mantener `workers.dev` / Comprar dominio | **Mantener `workers.dev`** (gratis, funcional) |
| **Monitoreo** | Railway logs / Sentry / Logtail | **Railway logs** incluidos gratis |

---

## 6. Checklist de Entrega Final

### Para VALIDACION_PUBLICA_COMPLETA:

- [ ] Backend desplegado en Railway/Fly.io/Cloud Run
- [ ] PostgreSQL creado y migraciones ejecutadas (`alembic upgrade head`)
- [ ] Variables de entorno producción configuradas en backend
- [ ] `BACKEND_URL` configurado en Cloudflare Pages Functions
- [ ] `dist/` deployado a Cloudflare Pages (auto-deploy desde GitHub)
- [ ] Health check: `curl https://nexus-api.up.railway.app/health` → 200
- [ ] Demo login: `curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo` → JWT
- [ ] CORS: `curl -X OPTIONS ...` → `Access-Control-Allow-Origin: https://nexusecommerceia.ramrmac.workers.dev`
- [ ] Login/Registro funcionan en navegador en `workers.dev`
- [ ] Modo invitado funcional con badge y restricciones
- [ ] Navegación módulos principales sin errores

---

## 7. Clasificación Final Actual

**BACKEND_REMOTO_PENDIENTE**

> El frontend está listo, el Worker proxy está implementado, los endpoints backend son seguros y funcionales. **Falta exclusivamente el despliegue del backend remoto y su configuración en Cloudflare Pages.**

---

## 8. Estimación de Tiempo Restante

| Actividad | Tiempo | Notas |
|-----------|--------|-------|
| Crear cuenta Railway + proyecto | 10 min | GitHub OAuth |
| Desplegar backend + PostgreSQL | 15 min | Auto-detecta Python/FastAPI |
| Configurar variables entorno | 10 min | Copy-paste desde docs |
| Configurar Cloudflare Pages Functions | 5 min | Una variable `BACKEND_URL` |
| Verificar conectividad completa | 10 min | Health + demo login + CORS |
| **TOTAL** | **~50 min** | **Un trabajo de una sesión** |

---

## 9. Contacto y Soporte

Para dudas durante el despliegue:
- Railway Docs: https://docs.railway.app/
- Cloudflare Pages Functions: https://developers.cloudflare.com/pages/platform/functions/
- FastAPI Deployment: https://fastapi.tiangolo.com/deployment/