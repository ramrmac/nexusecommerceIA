# NEXUS-CF-005 — Fase 2: Investigación de Infraestructura Remota

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Criterios de Evaluación

| Criterio | Requisito Mínimo | Deseable |
|----------|------------------|----------|
| **Docker** | Compose o contenedores nativos | Docker Compose v2 nativo |
| **Python** | 3.11+ | 3.11/3.12 |
| **PostgreSQL** | 15+ gestionado o self-hosted | Gestionado (backups, HA) |
| **RAM** | 1 GB total | 2+ GB |
| **CPU** | 0.5 vCPU | 1+ vCPU |
| **HTTPS** | Obligatorio | Auto-TLS (Let's Encrypt) |
| **Dominio** | Subdominio o custom | Custom + Workers.dev compatible |
| **Disponibilidad** | 99%+ para demo | 99.9%+ |
| **Costo** | $0/mes (free tier) | $0/mes sostenible |
| **Tarjeta** | No requerida | No requerida |
| **Suspensión** | Sin sleep agresivo | Always-on o wake rápido |

---

## 2. Proveedores Evaluados

### 2.1 Railway

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | $5 crédito/mes (~500h container 512MB) |
| **Docker** | ✅ Native (Dockerfile o Nixpacks) |
| **PostgreSQL** | ✅ Gestionado incluido ($1/mes después free tier) |
| **RAM/CPU** | 512MB / 0.5 vCPU (shared) |
| **HTTPS** | ✅ Auto (railway.app subdomain) |
| **Dominio Custom** | ✅ Gratis |
| **Sleep** | ✅ Hiberna tras 5 min inactividad |
| **Tarjeta** | ❌ No requerida para free tier |
| **Regiones** | US-West, US-East, EU-West |
| **Latencia LATAM** | Media (~150-200ms) |
| **Deploy** | GitHub auto-deploy, CLI `railway up` |

**Veredicto:** 🟢 **RECOMENDADO PRIMARIO** - Simple, free tier real, PostgreSQL incluido, buen DX.

---

### 2.2 Fly.io

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | 3 apps gratis (256MB RAM, 1 vCPU, 3GB NVMe) |
| **Docker** | ✅ Native (Dockerfile) |
| **PostgreSQL** | ⚠️ App separada (PostgreSQL cluster - gratis 1GB) |
| **RAM/CPU** | 256MB / 1 vCPU (shared) |
| **HTTPS** | ✅ Auto (fly.dev subdomain) |
| **Dominio Custom** | ✅ Gratis |
| **Sleep** | ❌ No hiberna (siempre activo) |
| **Tarjeta** | ✅ Requerida para verificación (no cobra) |
| **Regiones** | 30+ (incluye São Paulo - GRU) |
| **Latencia LATAM** | ✅ Excelente (~50-80ms desde GRU) |
| **Deploy** | `fly deploy` / GitHub Actions |

**Veredicto:** 🟡 **ALTERNATIVA SÓLIDA** - Mejor latencia LATAM, pero requiere tarjeta y no hiberna (consume horas free tier constantemente).

---

### 2.3 Google Cloud Run

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | 2M requests/mes, 360M vCPU-sec, 180M GiB-sec |
| **Docker** | ✅ Container images (Artifact Registry) |
| **PostgreSQL** | ❌ Cloud SQL (pago, ~$7/mes mínimo) |
| **RAM/CPU** | Hasta 8GB / 4 vCPU (pay per use) |
| **HTTPS** | ✅ Auto (run.app subdomain) |
| **Dominio Custom** | ✅ Gratis (Cloud Load Balancing) |
| **Sleep** | ✅ Scale to zero (cold start ~1-3s) |
| **Tarjeta** | ✅ Requerida (billing account) |
| **Regiones** | 30+ (incluye Santiago - SCL) |
| **Latencia LATAM** | ✅ Buena (~80-120ms desde SCL) |
| **Deploy** | `gcloud run deploy` / Cloud Build / GitHub |

**Veredicto:** 🟡 **BUENA OPCIÓN** - Scale to zero ideal, pero PostgreSQL managed cuesta dinero. Requiere configuración más compleja.

---

### 2.4 Render

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | Web Services: 512MB RAM, 0.1 vCPU (sleep 15 min) |
| **Docker** | ✅ Dockerfile + Docker Compose (preview) |
| **PostgreSQL** | ✅ Gestionado 90 días free, luego $7/mes |
| **RAM/CPU** | 512MB / 0.1 vCPU |
| **HTTPS** | ✅ Auto (onrender.com subdomain) |
| **Dominio Custom** | ✅ Gratis |
| **Sleep** | ✅ Hiberna 15 min inactividad |
| **Tarjeta** | ❌ No requerida |
| **Regiones** | Oregon, Frankfurt, Singapore |
| **Latencia LATAM** | Media-Alta (~200-300ms) |
| **Deploy** | GitHub auto-deploy |

**Veredicto:** 🟡 **ACEPTABLE** - Free tier generoso pero PostgreSQL expira a 90 días. Latencia alta desde LATAM.

---

### 2.5 Koyeb

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | 1 servicio gratis (512MB, 0.1 vCPU) |
| **Docker** | ✅ Dockerfile / GitHub |
| **PostgreSQL** | ❌ No gestionado free (solo pago) |
| **RAM/CPU** | 512MB / 0.1 vCPU |
| **HTTPS** | ✅ Auto (koyeb.app subdomain) |
| **Dominio Custom** | ✅ Gratis |
| **Sleep** | ✅ Scale to zero |
| **Tarjeta** | ❌ No requerida |
| **Regiones** | Frankfurt, Washington, Singapore |
| **Latencia LATAM** | Media-Alta |
| **Deploy** | GitHub / CLI |

**Veredicto:** 🔴 **NO RECOMENDADO** - Sin PostgreSQL free, límites muy bajos.

---

### 2.6 VPS Barato (Hetzner, DigitalOcean, Vultr, Contabo)

| Aspecto | Detalle |
|---------|---------|
| **Costo** | €4-6/mes (Hetzner CX22), $4-6/mes (DO/Vultr) |
| **Docker** | ✅ Total control |
| **PostgreSQL** | ✅ Self-hosted en mismo VPS |
| **RAM/CPU** | 2-4 GB / 1-2 vCPU dedicados |
| **HTTPS** | Manual (Caddy/Traefik + Let's Encrypt) |
| **Dominio Custom** | ✅ Total control |
| **Sleep** | ❌ Siempre activo (pagas 24/7) |
| **Tarjeta** | ✅ Requerida |
| **Latencia LATAM** | Variable (depende región) |
| **Mantenimiento** | Alto (SO, updates, backups, monitoring) |

**Veredicto:** 🔴 **NO PARA ESTA FASE** - Requiere tarjeta, costo recurrente, mantenimiento operativo alto. Solo si free tiers fallan.

---

### 2.7 Neon (PostgreSQL Serverless) + Cualquier Compute

| Aspecto | Detalle |
|---------|---------|
| **Free Tier** | 0.5 GB storage, 100h compute/mes, 1 proyecto |
| **PostgreSQL** | ✅ Serverless, auto-scale, branching |
| **Regiones** | AWS us-east-1, eu-west-1, ap-southeast-1 |
| **Latencia** | Buena desde us-east-1 |
| **Integración** | Connection pooling (PgBouncer) incluido |
| **Backups** | Point-in-time recovery (7 días free) |

**Veredicto:** 🟢 **EXCELENTE PARA DB** - Combina con Railway/Fly.io/Cloud Run para compute.

---

## 3. Matriz Comparativa Resumida

| Proveedor | Docker | PostgreSQL | RAM Free | CPU Free | HTTPS | Custom Domain | Tarjeta | Sleep | LATAM Latency | Veredicto |
|-----------|--------|------------|----------|----------|-------|---------------|---------|-------|---------------|-----------|
| **Railway** | ✅ | ✅ Gestionado | 512MB | 0.5 vCPU | ✅ | ✅ | ❌ | 5 min | Media | 🟢 **PRIMARIO** |
| **Fly.io** | ✅ | App separada | 256MB | 1 vCPU | ✅ | ✅ | ✅ | No | 🟢 Excelente | 🟡 Alternativa |
| **Cloud Run** | ✅ | ❌ Pago | Pay per use | Pay per use | ✅ | ✅ | ✅ | Scale to zero | 🟡 Buena | 🟡 Alternativa |
| **Render** | ✅ | 90 días free | 512MB | 0.1 vCPU | ✅ | ✅ | ❌ | 15 min | 🔴 Alta | 🟡 Backup |
| **Koyeb** | ✅ | ❌ | 512MB | 0.1 vCPU | ✅ | ✅ | ❌ | Scale to zero | Media | 🔴 No |
| **VPS** | ✅ | Self-hosted | N/A | N/A | Manual | ✅ | ✅ | No | Variable | 🔴 No fase |

---

## 4. Arquitectura Recomendada

### Opción A: Railway (Primaria - Simplicidad Máxima)

```
┌─────────────────────────────────────────────────────────────────┐
│                      RAILWAY PROJECT                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │  Backend Service│    │  PostgreSQL DB  │                    │
│  │  (Dockerfile)   │◄───►│  (Managed)      │                    │
│  │  512MB / 0.5CPU │    │  1GB storage    │                    │
│  └─────────────────┘    └─────────────────┘                    │
│         │                       │                               │
│         ▼                       ▼                               │
│  railway.app subdomain    Internal networking                   │
│  https://nexus-api.up.railway.app                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   CLOUDFLARE PAGES                              │
│  Frontend Estático (GitHub → Cloudflare Pages)                 │
│  VITE_API_BASE_URL=https://nexus-api.up.railway.app/api/v1     │
│  https://nexusecommerceia.ramrmac.workers.dev                  │
└─────────────────────────────────────────────────────────────────┘
```

**Ventajas:**
- Un solo proyecto Railway (backend + DB)
- Deploy automático desde GitHub
- $5 crédito/mes ≈ 720h container 512MB (suficiente 24/7 si no hiberna)
- PostgreSQL managed con backups
- Variables de entorno en dashboard
- Logs y métricas incluidas

**Configuración Railway:**
```toml
# railway.toml (opcional)
[build]
builder = "dockerfile"
dockerfilePath = "Dockerfile.backend"

[deploy]
healthcheckPath = "/health/ready"
healthcheckTimeout = 100
restartPolicyType = "on_failure"
restartPolicyMaxRetries = 3

[environments.production]
variables = { ENVIRONMENT = "production", DEBUG = "false" }
```

---

### Opción B: Fly.io + Neon (Alternativa - Mejor Latencia LATAM)

```
┌─────────────────────────────────────────────────────────────────┐
│  FLY.IO (Backend)           NEON (PostgreSQL)                  │
│  ┌─────────────────┐       ┌─────────────────┐                 │
│  │  Backend App    │◄─────►│  PostgreSQL     │                 │
│  │  (Dockerfile)   │       │  Serverless     │                 │
│  │  Region: GRU    │       │  Region: us-east│                 │
│  │  256MB RAM      │       │  0.5 GB free    │                 │
│  └─────────────────┘       └─────────────────┘                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  CLOUDFLARE PAGES (Frontend)                                    │
└─────────────────────────────────────────────────────────────────┘
```

**Ventajas:**
- Región São Paulo (GRU) - latencia mínima LATAM
- Neon PostgreSQL serverless - escala a cero, branching
- 3 apps free tier en Fly.io

**Desventajas:**
- Requiere tarjeta de crédito
- No hiberna (consume horas free tier 24/7)
- Dos proveedores separados
- Configuración más compleja (secrets, networking)

---

### Opción C: Cloud Run + Neon (Alternativa - Serverless Nativo)

```
┌─────────────────────────────────────────────────────────────────┐
│  GOOGLE CLOUD RUN         NEON (PostgreSQL)                    │
│  ┌─────────────────┐       ┌─────────────────┐                 │
│  │  Backend Container│◄────►│  PostgreSQL     │                 │
│  │  Scale to zero    │       │  Serverless     │                 │
│  │  Pay per request  │       │  0.5 GB free    │                 │
│  └─────────────────┘       └─────────────────┘                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  CLOUDFLARE PAGES (Frontend)                                    │
└─────────────────────────────────────────────────────────────────┘
```

**Ventajas:**
- Scale to zero real (costo = 0 si no hay tráfico)
- Infraestructura Google grade
- Neon integra nativamente

**Desventajas:**
- Requiere GCP billing account + tarjeta
- Cold start notable (~2-3s primera request)
- Configuración más compleja (Artifact Registry, IAM, VPC)
- Cloud SQL no free (Neon sí)

---

## 5. Recomendación Final

### 🏆 **ARQUITECTURA SELECCIONADA: Railway (Opción A)**

**Justificación:**
1. **Costo $0 real** - Free tier sin tarjeta, $5 crédito/mes cubre 24/7
2. **Simplicidad** - Un proyecto, un deploy, DB incluida
3. **DX excelente** - CLI, dashboard, logs, metrics, env vars UI
4. **PostgreSQL managed** - Backups, PITR, connection pooling
5. **Dominio custom gratis** - `nexus-api.railway.app` o custom
6. **Compatible Cloudflare** - Frontend en Pages, backend en Railway

### 📋 **Plan de Acción Inmediato**

1. **Crear cuenta Railway** (GitHub OAuth, sin tarjeta)
2. **New Project → Deploy from GitHub repo**
3. **Add PostgreSQL service** (mismo proyecto)
4. **Configurar variables de entorno** (dashboard Railway)
5. **Deploy automático** → obtener URL `https://nexus-api.up.railway.app`
6. **Actualizar frontend** `VITE_API_BASE_URL=https://nexus-api.up.railway.app/api/v1`
7. **Deploy frontend a Cloudflare Pages** (GitHub → Pages)
8. **Configurar CORS** en backend: `CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]`
9. **Probar login/registro desde dominio público**

---

## 6. Costos y Límites Documentados

### Railway Free Tier (Actual 2024-2025)

| Recurso | Límite | Notas |
|---------|--------|-------|
| Crédito mensual | $5 | ~720h container 512MB |
| RAM container | 512MB | Soft limit |
| CPU | 0.5 vCPU | Shared |
| Storage DB | 1 GB | PostgreSQL incluido |
| Backup DB | 7 días | Point-in-time |
| Custom domains | Ilimitados | Gratis |
| SSL | Auto | Let's Encrypt |
| Logs retención | 30 días | |
| Métricas | Básicas | CPU, RAM, Network |

### Neon Free Tier (Para DB alternativa)

| Recurso | Límite |
|---------|--------|
| Storage | 0.5 GB |
| Compute hours | 100h/mes |
| Proyectos | 1 |
| Branching | Ilimitado |
| PITR | 7 días |
| Connection pooling | Incluido (PgBouncer) |

---

## 7. Riesgos Identificados

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Railway cambia free tier | Media | Alto | Migración a Fly.io/Neon documentada |
| Sleep 5 min rompe demo | Alta | Medio | Warm-up script / ping externo |
| RAM 512MB insuficiente | Media | Alto | Optimizar: desactivar Ollama, workers=1 |
| Cold start PostgreSQL | Baja | Medio | Connection pooling (PgBouncer) |
| Latencia LATAM ~200ms | Media | Bajo | Acceptable para demo/jueces |
| PEY webhook URL | Alta | Medio | Configurar `PEY_WEBHOOK_PUBLIC_URL` en Railway |

---

## 8. Próximos Pasos (Fase 3+)

1. **Implementar Dockerfiles** (ya documentados en 01-ARQUITECTURA-DOCKER.md)
2. **Crear railway.json / railway.toml** para configuración deploy
3. **Configurar GitHub Actions** para deploy automático frontend → Cloudflare Pages
4. **Variables de entorno producción** en Railway dashboard
5. **Probar conectividad** end-to-end desde workers.dev
6. **Documentar operación** (backup, restore, scaling, logs)

---