# NEXUS-CF-008 — Análisis de Costos y Límites Cloudflare

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** 10 — Costos y Límites

---

## 1. Plan Gratuito Cloudflare — Resumen Ejecutivo

| Producto | Límite Gratuito | Nexus Estimado | Suficiente |
|----------|-----------------|----------------|------------|
| **Workers** | 100,000 req/día | ~5,000/día (demo) | ✅ 20x margen |
| **Workers CPU** | 10ms/req | ~5ms/req | ✅ |
| **Workers Memory** | 128MB | ~50MB | ✅ |
| **Python Workers** | 100,000 invoc/día | ~5,000/día | ✅ 20x margen |
| **Static Assets** | 500K req/mes | ~50K/mes | ✅ 10x margen |
| **D1 Database** | 5GB storage | ~500MB | ✅ 10x margen |
| **D1 Row Reads** | 5M/día | ~50K/día | ✅ 100x margen |
| **D1 Row Writes** | 100K/día | ~1K/día | ✅ 100x margen |
| **KV Storage** | 1GB, 1M reads/día | ~10MB, 10K/día | ✅ |
| **KV Writes** | 1M/día | ~1K/día | ✅ |
| **Workers AI** | 10M neurones/día | ~100K/día | ✅ |
| **R2** | 10GB | 0 (opcional) | ✅ |
| **Pages** | Builds ilimitados | 1 build/deploy | ✅ |
| **Custom Domains** | Ilimitados | 1 (workers.dev) | ✅ |

**Conclusión:** El plan gratuito cubre holgadamente las necesidades de demo/hackatón.

---

## 2. Estimación de Uso Real (Demo Hackatón)

### 2.1 Tráfico Estimado

| Métrica | Valor | Cálculo |
|---------|-------|---------|
| Usuarios concurrentes | 20 | Jueces + equipo |
| Requests/usuario/sesión | 50 | Login + 5 módulos × 10 req |
| Sesiones/día | 100 | 5 días hackatón |
| **Total req/día** | **5,000** | 100 × 50 |
| **Total req/mes** | **150,000** | 5,000 × 30 |

### 2.2 Desglose por Endpoint

| Endpoint | Frecuencia | % Total | Req/día |
|----------|------------|---------|---------|
| `/health` | Monitoreo | 5% | 250 |
| `/auth/demo` | Inicio sesión | 10% | 500 |
| `/auth/login` | Login real | 5% | 250 |
| `/auth/register` | Registro | 2% | 100 |
| `/auth/me` | Perfil | 10% | 500 |
| `/dashboard/summary` | Dashboard | 15% | 750 |
| `/products` | Productos | 8% | 400 |
| `/payments/transactions` | Pagos | 5% | 250 |
| `/sales/leads` | Leads | 8% | 400 |
| `/workflows` | Workflows | 5% | 250 |
| `/analytics/overview` | Analytics | 5% | 250 |
| `/api/v1/*` (resto) | Navegación | 22% | 1,100 |
| **Static Assets** | JS/CSS/IMG | - | ~5,000 |

### 2.3 Base de Datos D1

| Operación | Frecuencia | Row Reads/día | Row Writes/día |
|-----------|------------|---------------|----------------|
| Login/Register | 100/día | 200 | 100 |
| Demo login | 500/día | 500 | 0 |
| Dashboard queries | 500/día | 5,000 | 0 |
| CRUD Products | 50/día | 500 | 50 |
| CRUD Leads | 50/día | 500 | 50 |
| CRUD Workflows | 30/día | 300 | 30 |
| Payments | 50/día | 500 | 50 |
| **Total** | | **7,500** | **280** |

**Margen D1:** 5M reads/día → 666x margen | 100K writes/día → 357x margen

---

## 3. Costos Proyectados (Si Excede Free Tier)

### 3.1 Workers (Pay-as-you-go)
| Concepto | Precio | Estimado Nexus |
|----------|--------|----------------|
| Requests | $0.30/M | $0.045/mes (150K) |
| CPU Time | $0.02/M CPU-hr | ~$0.01/mes |
| **Total Workers** | | **~$0.05/mes** |

### 3.2 D1 Database
| Concepto | Precio | Estimado Nexus |
|----------|--------|----------------|
| Storage | $0.75/GB/mes | $0.38/mes (500MB) |
| Row Reads | $0.001/M | $0.007/mes |
| Row Writes | $1.00/M | $0.0003/mes |
| **Total D1** | | **~$0.39/mes** |

### 3.3 KV
| Concepto | Precio | Estimado Nexus |
|----------|--------|----------------|
| Storage | $0.50/GB/mes | $0.005/mes |
| Operations | $0.50/M | $0.005/mes |
| **Total KV** | | **~$0.01/mes** |

### 3.4 Workers AI
| Modelo | Precio/1K tokens | Uso estimado |
|--------|------------------|--------------|
| Llama-3-8B | $0.011/1M input + $0.011/1M output | 100K tokens/día → $0.33/mes |

### 3.5 Total Mensual Estimado (Si Excede Free Tier)

| Componente | Costo/Mes |
|------------|-----------|
| Workers | $0.05 |
| D1 Database | $0.39 |
| KV | $0.01 |
| Workers AI | $0.33 |
| **TOTAL** | **$0.78/mes** |

**Incluso pagando, el costo es < $1/mes.**

---

## 4. Límites Críticos y Monitoreo

### 4.1 Alertas Recomendadas

| Métrica | Umbral Alerta | Acción |
|---------|---------------|--------|
| Workers req/día | > 80,000 | Optimizar cache, revisar bots |
| Workers CPU avg | > 8ms | Optimizar queries, cache |
| D1 Row Reads/día | > 4M | Índices, query optimization |
| D1 Storage | > 4GB | Archivar datos antiguos |
| KV Operations/día | > 800K | Revisar rate limiting keys |
| Workers AI Neurones | > 8M/día | Cambiar modelo más pequeño |

### 4.2 Dashboard Monitoreo

```bash
# Script monitoreo diario
#!/bin/bash
curl -s "https://api.cloudflare.com/client/v4/accounts/$ACCOUNT_ID/workers/scripts/nexuscommerceia/tail" \
  -H "Authorization: Bearer $CF_API_TOKEN" | jq '.result[] | select(.outcome=="ok") | .cpu_time' | awk '{sum+=$1} END {print "Avg CPU:", sum/NR}'
```

---

## 5. Comparativa: Arquitectura Actual vs Cloudflare Workers

| Aspecto | Arquitectura Actual (Railway + Pages) | Cloudflare Workers Unificado |
|---------|----------------------------------------|------------------------------|
| **Costo Mensual** | $0 (free tiers) | $0 (free tier) |
| **Backend Hosting** | Railway (512MB RAM) | Workers (128MB, CPU 10ms) |
| **Database** | PostgreSQL (Neon/Railway) | D1 (SQLite nativo) |
| **Frontend** | Cloudflare Pages | Workers Static Assets |
| **API Proxy** | Worker Functions | Nativo (mismo Worker) |
| **Latencia API** | ~150ms (cross-region) | **~50ms (mismo Worker)** |
| **Cold Start** | ~2-5s (Railway hibernado) | **~0-50ms (V8 isolates)** |
| **Deploy** | 2 pasos (Pages + Railway) | **1 paso (Workers Builds)** |
| **Rollback** | Manual | **Instantáneo (versiones)** |
| **SSL/TLS** | Automático | Automático |
| **Custom Domain** | Gratis | Gratis |
| **Observabilidad** | Railway logs + CF Analytics | **Workers Analytics nativo** |

**Ventaja Workers Unificado:** Menor latencia, deploy atómico, menor complejidad operativa.

---

## 6. Optimizaciones para Mantenerse en Free Tier

### 6.1 Caching Estratégico

```python
# Cache TTL recomendados
CACHE_TTL = {
    "/health": 60,
    "/health/db": 30,
    "/api/v1/dashboard/summary": 60,
    "/api/v1/products": 300,
    "/api/v1/market/niches": 600,
    "/api/v1/analytics/overview": 300,
}
```

### 6.2 Database Optimizations

```sql
-- Índices críticos para D1
CREATE INDEX idx_transactions_workspace_status ON transactions(workspace_id, status);
CREATE INDEX idx_transactions_workspace_origin ON transactions(workspace_id, origin);
CREATE INDEX idx_leads_workspace_stage ON leads(workspace_id, stage);
CREATE INDEX idx_workflows_workspace_status ON workflows(workspace_id, status);
```

### 6.3 Rate Limiting Inteligente

```python
# Límites por endpoint
RATE_LIMITS = {
    "/api/v1/auth/login": "5/minute",
    "/api/v1/auth/register": "3/minute",
    "/api/v1/auth/demo": "10/minute",
    "/api/v1/payments/cobros": "10/minute",
    "/api/v1/analytics/overview": "30/minute",
    "default": "60/minute",
}
```

---

## 7. Plan de Contingencia: Si Free Tier No Basta

### 7.1 Trigger: Workers Requests > 80K/día

| Acción | Costo | Tiempo |
|--------|-------|--------|
| Habilitar cache agresivo (Cloudflare Cache Rules) | $0 | Inmediato |
| Implementar cache KV para queries frecuentes | $0 | 1 hora |
| Mover analytics pesados a batch nocturno | $0 | 2 horas |
| Upgrade a Workers Paid ($5/mes) | $5/mes | Inmediato |

### 7.2 Trigger: D1 Row Reads > 4M/día

| Acción | Costo | Tiempo |
|--------|-------|--------|
| Añadir índices faltantes | $0 | 30 min |
| Implementar cache KV para dashboards | $0 | 2 horas |
| Paginación obligatoria en listados | $0 | 1 hora |
| Upgrade D1 Paid ($5/mes) | $5/mes | Inmediato |

### 7.3 Trigger: Workers AI > 8M neurones/día

| Acción | Costo | Tiempo |
|--------|-------|--------|
| Cambiar a modelo más pequeño (qwen2:1.5b) | $0 | Inmediato |
| Cache respuestas IA frecuentes (KV) | $0 | 1 hora |
| Desactivar IA no crítica | $0 | Inmediato |
| API externa gratuita (HF, OpenRouter) | $0-10/mes | 2 horas |

---

## 8. Resumen Financiero

| Escenario | Costo Mensual | Comentario |
|-----------|---------------|------------|
| **Free Tier (Demo actual)** | **$0.00** | ✅ Objetivo principal |
| **Free Tier + Optimizaciones** | **$0.00** | Margen 10-100x |
| **Light Usage (2x demo)** | **$0.50** | Free tier suficiente |
| **Moderate Usage (10x demo)** | **$2.00** | Requiere 1-2 upgrades |
| **Production Real (100x demo)** | **$15-25** | Múltiples upgrades |

---

## 9. Conclusión

**CLASIFICACIÓN: COSTOS_VALIDADOS_FREE_TIER**

> La arquitectura unificada en Cloudflare Workers **cabe completamente en el plan gratuito** para el caso de uso de demo/hackatón.
> 
> **Márgenes de seguridad:** 10x-100x en todas las métricas críticas.
> 
> **Costo real si excede:** < $1/mes incluso con 10x tráfico de demo.
> 
> **No se requieren tarjetas de crédito, facturación ni contratos** para la demo del hackatón.
> 
> **Recomendación:** Proceder con arquitectura Workers unificada. Monitorear métricas en dashboard Cloudflare durante el hackatón.

---

## 10. Checklist Pre-Deploy Costos

- [ ] Verificar cuenta Cloudflare en plan Free
- [ ] Confirmar Workers, Pages, D1, KV, AI habilitados
- [ ] Configurar alertas en dashboard (80% límites)
- [ ] Revisar `wrangler.toml` bindings correctos
- [ ] Secrets configurados en dashboard (no en código)
- [ ] Build frontend con `VITE_API_BASE_URL=/api/v1`
- [ ] `wrangler deploy` en staging → validar métricas
- [ ] Deploy producción → monitorear 24h
- [ ] Documentar procedimiento rollback