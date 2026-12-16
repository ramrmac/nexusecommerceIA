# NEXUS-CF-008 — Guía de Operación y Mantenimiento

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** 12 — Documentación de Operación

---

## 1. Arquitectura en Producción

```
┌─────────────────────────────────────────────────────────────────┐
│                    CLOUDFLARE WORKERS PRODUCCIÓN                │
│  https://nexusecommerceia.ramrmac.workers.dev                  │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
       ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
       │   ASSETS    │ │  PYTHON     │ │   BINDINGS  │
       │  (Frontend) │ │  WORKER     │ │             │
       │             │ │  (FastAPI)  │ │  DB (D1)    │
       │  / → SPA    │ │             │ │  KV (RL)    │
       │  /assets/*  │ │  /api/v1/*  │ │  AI (W.AI)  │
       └─────────────┘ └─────────────┘ └─────────────┘
```

---

## 2. Despliegue

### 2.1 Despliegue Automático (GitHub Actions)

```bash
# Trigger: push a main
# Workflow: .github/workflows/deploy.yml
# Pasos:
# 1. Build frontend: VITE_API_BASE_URL=/api/v1 npm run build
# 2. Install Python deps: pip install -r requirements.txt
# 3. Tests: pytest backend/tests/
# 4. Deploy: wrangler deploy --env production
```

### 2.2 Despliegue Manual (Emergencia)

```bash
# Prerrequisitos
npm ci
VITE_API_BASE_URL=/api/v1 npm run build
pip install -r requirements.txt

# Deploy
wrangler deploy --env production

# Verificar
curl https://nexusecommerceia.ramrmac.workers.dev/health
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo
```

### 2.3 Variables de Entorno (Cloudflare Dashboard)

| Variable | Valor | Dónde |
|----------|-------|-------|
| `SECRET_KEY` | `openssl rand -base64 32` | **Secrets** |
| `PEY_API_KEY` | Credencial PEY | **Secrets** |
| `PEY_API_SECRET` | Credencial PEY | **Secrets** |
| `PEY_WEBHOOK_SECRET` | `openssl rand -base64 32` | **Secrets** |
| `BACKEND_URL` | (no aplica - mismo Worker) | - |
| `ENVIRONMENT` | `production` | **Vars** |
| `DEBUG` | `false` | **Vars** |
| `CORS_ORIGINS` | `["https://nexusecommerceia.ramrmac.workers.dev"]` | **Vars** |
| `PEY_SANDBOX` | `false` | **Vars** |
| `PEY_WEBHOOK_PUBLIC_URL` | `https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey` | **Vars** |

---

## 3. Monitoreo Diario

### 3.1 Health Checks Automatizados

```bash
#!/bin/bash
# monitor.sh - Ejecutar cada 5 min via cron

URL="https://nexusecommerceia.ramrmac.workers.dev"

# Health check
HEALTH=$(curl -s -o /dev/null -w "%{http_code}" "$URL/health")
if [ "$HEALTH" != "200" ]; then
    echo "ALERT: Health check failed ($HEALTH)"
    # Notificar Slack/Email
fi

# DB Health
DB_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" "$URL/health/db")
if [ "$DB_HEALTH" != "200" ]; then
    echo "ALERT: DB Health failed ($DB_HEALTH)"
fi

# Demo login
DEMO=$(curl -s -X POST "$URL/api/v1/auth/demo" -H "Content-Type: application/json")
TOKEN=$(echo "$DEMO" | jq -r .access_token)
if [ -z "$TOKEN" ] || [ "$TOKEN" = "null" ]; then
    echo "ALERT: Demo login failed"
fi
```

### 3.2 Dashboard Cloudflare

**Workers Analytics:** `https://dash.cloudflare.com/.../workers/nexuscommerceia/analytics`
- Requests/día, CPU time, Errors, Latencia P50/P99

**D1 Analytics:** `https://dash.cloudflare.com/.../d1/nexus-db`
- Row reads/writes, Storage, Query latency

**KV Analytics:** `https://dash.cloudflare.com/.../kv/rate-limit`
- Operations, Storage usage

**Workers AI Analytics:** `https://dash.cloudflare.com/.../ai`
- Neurones usados, Modelos, Latencia

---

## 4. Operaciones Comunes

### 4.1 Rotación de Secretos (Mensual)

```bash
# 1. Generar nuevos secrets
NEW_SECRET_KEY=$(openssl rand -base64 32)
NEW_WEBHOOK_SECRET=$(openssl rand -base64 32)

# 2. Actualizar en Cloudflare Dashboard > Workers > Settings > Secrets
# SECRET_KEY = $NEW_SECRET_KEY
# PEY_WEBHOOK_SECRET = $NEW_WEBHOOK_SECRET

# 3. Verificar funcionamiento
curl -X POST https://nexus.workers.dev/api/v1/auth/demo

# 4. Invalidar tokens antiguos (opcional)
# Los tokens existentes expirarán en 30 min (ACCESS_TOKEN_EXPIRE_MINUTES)
```

### 4.2 Rotación de PEY Credentials (Trimestral)

```bash
# 1. Generar nuevas credenciales en panel PEY
# 2. Actualizar en Cloudflare Dashboard > Secrets:
#    PEY_API_KEY, PEY_API_SECRET, PEY_WEBHOOK_SECRET
# 3. Actualizar PEY_WEBHOOK_PUBLIC_URL en Vars si cambió dominio
# 4. Probar webhook:
curl -X POST https://nexus.workers.dev/api/v1/payments/webhooks/pey \
  -H "Content-Type: application/json" \
  -d '{"event":"test"}'
```

### 4.3 Limpieza KV Rate Limit (Semanal)

```bash
# Los entries expiran automáticamente (TTL = window)
# Pero podemos limpiar keys huérfanas:

# Via wrangler CLI:
wrangler kv:namespace list --binding RATE_LIMIT_KV | jq -r '.[] | select(.expiration < now) | .key' | xargs -I {} wrangler kv:key delete {} --binding RATE_LIMIT_KV
```

---

## 5. Escalado y Performance

### 5.1 Métricas Clave a Observar

| Métrica | Normal | Alerta | Acción |
|---------|--------|--------|--------|
| CPU Time (p99) | < 10ms | > 50ms | Optimizar queries, añadir índices |
| Latency P99 | < 200ms | > 1s | Cache, connection pooling |
| Error Rate | < 0.1% | > 1% | Revisar logs, rollback si deploy reciente |
| D1 Row Reads | < 1M/día | > 4M/día | Cache KV, optimizar queries |
| KV Operations | < 500K/día | > 800K/día | Aumentar window rate limit |

### 5.2 Optimizaciones Rápidas

```python
# 1. Cache dashboard en KV (TTL 60s)
async def get_dashboard_cached(kv, workspace_id):
    cached = await kv.get(f"dashboard:{workspace_id}", type="json")
    if cached: return cached
    data = await compute_dashboard(workspace_id)
    await kv.put(f"dashboard:{workspace_id}", data, expiration_ttl=60)
    return data

# 2. Connection pooling D1 (ya nativo en Workers)
# 3. Batch inserts para webhooks PEY
async def batch_webhook_process(events):
    await d1.batch([d1.prepare(sql).bind(*e) for e in events])
```

---

## 6. Backup y Recuperación

### 6.1 Backup D1 (Automático + Manual)

```bash
# Backup automático: Cloudflare hace point-in-time recovery (7 días)
# Backup manual antes de migraciones:

wrangler d1 export nexus-db --output backup-$(date +%Y%m%d).sql

# Restaurar:
wrangler d1 execute nexus-db --file backup-20241217.sql
```

### 6.2 Backup KV (Rate Limits)

```bash
# Export rate limit config (no datos, solo config)
wrangler kv:namespace list --binding RATE_LIMIT_KV > kv-backup-$(date +%Y%m%d).json
```

### 6.3 Rollback de Deploy

```bash
# Ver versiones
wrangler versions list

# Rollback a versión anterior
wrangler rollback <version-id>

# O redeploy commit anterior:
git revert HEAD
git push origin main  # Trigger auto-deploy
```

---

## 6. Incidentes Comunes y Resolución

| Incidente | Síntoma | Diagnóstico | Resolución |
|-----------|---------|-------------|------------|
| **Health check 503** | `/health` OK, `/health/db` 503 | D1 connection failed | Verificar binding D1, recrear DB si corrupta |
| **Demo login 500** | POST /auth/demo → 500 | JWT secret mismatch | Verificar SECRET_KEY en Secrets, rotar si necesario |
| **CORS Error** | Browser blocks API calls | CORS_ORIGINS no incluye workers.dev | Actualizar CORS_ORIGINS en Vars, redeploy |
| **Demo write 403 expected** | Demo user tries write | ✅ Comportamiento correcto | Documentar, no es bug |
| **PEY Webhook 500** | Webhook fails | Signature validation fail | Verificar PEY_WEBHOOK_SECRET, timestamp validation |
| **Workers AI 503** | AI calls fail | Quota exceeded / model unavailable | Cambiar modelo, fallback a proveedor externo |
| **D1 Query Timeout** | Queries > 30s | Missing indexes, full scans | Añadir índices, optimizar queries |
| **KV Rate Limit False Positive** | Legit users blocked | Key collision, window too small | Aumentar window, usar user_id + endpoint como key |

---

## 7. Logs y Debugging

### 7.1 Acceso a Logs

```bash
# Logs en tiempo real (tail)
wrangler tail --format=pretty

# Filtrar por nivel
wrangler tail --format=json | jq 'select(.level=="error")'

# Filtrar por request ID
wrangler tail --format=json | jq 'select(.request_id=="abc-123")'
```

### 7.2 Structured Logging (JSON)

```python
# En backend/app/main.py - ya configurado
import logging
import json

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", None),
        }
        return json.dumps(log)

# Configurar en production
if settings.ENVIRONMENT == "production":
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.root.handlers = [handler]
```

### 7.3 Debugging Commands

```bash
# Ver bindings activos
wrangler d1 info nexus-db
wrangler kv:namespace list --binding RATE_LIMIT_KV
wrangler ai list

# Test D1 directo
wrangler d1 execute nexus-db --command "SELECT COUNT(*) FROM users"

# Test KV directo
wrangler kv:key get "ratelimit:test-key" --binding RATE_LIMIT_KV

# Test Workers AI
wrangler ai run @cf/meta/llama-3-8b-instruct --prompt "Hello"
```

---

## 8. Seguridad Continua

### 8.1 Checklist Mensual

- [ ] Rotar `SECRET_KEY` y `PEY_WEBHOOK_SECRET`
- [ ] Revisar logs de errores (últimos 30 días)
- [ ] Verificar métricas D1/KV/AI en dashboard
- [ ] Revisar alerts de Cloudflare (email/Slack)
- [ ] Verificar expiración certificados SSL (auto-managed)
- [ ] Revisar dependencias Python (`pip-audit` o `safety`)
- [ ] Verificar `pip list --outdated` para dependencies

### 8.2 Auditoría Trimestral

- [ ] Rotar credenciales PEY
- [ ] Revisar access logs por IPs sospechosas
- [ ] Verificar rate limiting effectiveness
- [ ] Audit JWT tokens (expiración, claims)
- [ ] Revisar D1 storage growth trend
- [ ] Backup manual D1 + KV config
- [ ] Test rollback procedure
- [ ] Actualizar dependencias (security patches)

---

## 8. Contactos y Escalación

| Nivel | Contacto | Canal | SLA |
|-------|----------|-------|-----|
| **L1 - Operaciones** | Equipo Dev | Slack #nexus-ops | 15 min |
| **L2 - Backend** | Tech Lead | Slack + Llamada | 30 min |
| **L3 - Infra** | Cloudflare Support | Dashboard Ticket | 1-4 horas |
| **L4 - Crítico** | CTO | Teléfono directo | Inmediato |

### 8.3 Runbook: Incidente Crítico (SEV-1)

```markdown
## SEV-1: Servicio completamente caído

1. **Confirmar**: Verificar health checks + logs
2. **Comunicar**: #nexus-alerts + statuspage
3. **Diagnosticar**: Logs + métricas (últimos 15 min)
4. **Mitigar**: 
   - Si deploy reciente → rollback inmediato
   - Si D1 caído → verificar binding, recrear si necesario
   - Si Workers AI caído → desactivar IA temporalmente
5. **Resolver**: Fix root cause
6. **Verificar**: Health checks + smoke tests
6. **Post-mortem**: Documentar en 24h
```

---

## 9. Referencias Rápidas

### 9.1 Comandos Frecuentes

```bash
# Deploy
wrangler deploy --env production

# Logs
wrangler tail --format=pretty

# D1 Query
wrangler d1 execute nexus-db --command "SELECT * FROM users LIMIT 5"

# KV Get
wrangler kv:key get "key" --binding RATE_LIMIT_KV

# AI Test
wrangler ai run @cf/meta/llama-3-8b-instruct --prompt "test"

# Secrets
wrangler secret put SECRET_KEY --env production
wrangler secret list --env production

# Rollback
wrangler rollback <version> --env production
```

### 9.2 URLs Útiles

| Recurso | URL |
|---------|-----|
| Workers Dashboard | https://dash.cloudflare.com/.../workers/nexuscommerceia |
| D1 Database | https://dash.cloudflare.com/.../d1/nexus-db |
| KV Namespaces | https://dash.cloudflare.com/.../kv |
| Workers AI | https://dash.cloudflare.com/.../ai |
| Pages (Frontend) | https://dash.cloudflare.com/.../pages/nexuscommerceia |
| Analytics | https://dash.cloudflare.com/.../analytics |
| Logs (Tail) | `wrangler tail` |

---

## 10. Checklist Operativo Diario

- [ ] Health checks OK (automatizado)
- [ ] Error rate < 0.1% (dashboard)
- [ ] Latency P99 < 500ms (dashboard)
- [ ] D1 row reads < 80% límite (dashboard)
- [ ] KV operations < 80% límite (dashboard)
- [ ] Workers AI neurones < 80% límite (dashboard)
- [ ] No alerts en Slack/email
- [ ] Deploy reciente verificado (si aplica)

---

## 11. Clasificación

**OPERACION_DOCUMENTADA**

> Guía completa de operación para la arquitectura unificada en Cloudflare Workers.
> Incluye despliegue, monitoreo, operaciones comunes, troubleshooting, backup, seguridad y escalación.
> Listo para uso en producción por el equipo de operaciones.