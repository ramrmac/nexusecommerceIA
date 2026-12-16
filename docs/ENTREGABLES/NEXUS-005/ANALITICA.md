# Analítica Comercial — NEXUS-005 Fase F

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_NO_VERIFICADA (modelos y endpoints listos, frontend pendiente)

## 1. Resumen

El módulo **Analítica** proporciona consultas agregadas y reportes sobre toda la actividad comercial, separando métricas reales de simuladas, y comisiones pendientes de confirmadas.

## 2. Modelo de datos

### Analytics (app/models/analytics.py)
```python
class AnalyticsEvent(BaseModel):
    """Evento atómico para analítica (event sourcing)."""
    event_type: str                     # page_view, click, lead_capture, conversion, payment, etc.
    entity_type: str                    # offer, campaign, landing_page, lead, product
    entity_id: UUID
    workspace_id: UUID
    user_id: UUID | None
    properties: dict                    # JSON flexible: {amount, currency, source, ...}
    timestamp: datetime
    
    # Para separar real vs simulado
    is_simulated: bool = False
    simulation_source: str | None       # mock_data | test | demo
```

### MetricSnapshot (app/models/analytics.py)
```python
class MetricSnapshot(BaseModel):
    """Snapshot diario de métricas agregadas."""
    date: date
    workspace_id: UUID
    
    # Market Intelligence
    niches_researched: int
    opportunities_discovered: int
    opportunities_evaluated: int
    
    # Product Discovery
    products_evaluated: int
    products_promoted: int              # recommendation=promote
    avg_commission_rate: float
    
    # Ofertas
    offers_created: int
    offers_active: int
    total_clicks: int
    total_conversions: int
    revenue_generated: float
    commissions_verified: float
    commissions_pending: float
    
    # Campañas
    campaigns_active: int
    campaigns_completed: int
    leads_captured: int
    leads_converted: int
    
    # Leads
    leads_new: int
    leads_qualified: int
    leads_lost: int
    avg_lead_score: float
    
    # Conversaciones
    conversations_started: int
    conversations_resolved: int
    avg_response_time_seconds: float
    avg_satisfaction: float
    
    # Agentes
    agent_tasks_executed: int
    agent_tasks_success: int
    agent_avg_latency_ms: float
    
    # Workflows
    workflow_executions: int
    workflow_completions: int
    workflow_avg_duration_seconds: float
    
    # Separación real/simulado
    real_revenue: float
    simulated_revenue: float
    real_commissions: float
    simulated_commissions: float
```

## 3. Endpoints API (app/api/v1/endpoints/analytics.py)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/analytics/overview` | KPIs generales del workspace |
| GET | `/api/v1/analytics/market` | Métricas de Market Intelligence |
| GET | `/api/v1/analytics/products` | Métricas de Product Discovery |
| GET | `/api/v1/analytics/offers` | Métricas de Ofertas y Conversiones |
| GET | `/api/v1/analytics/campaigns` | Métricas de Campañas |
| GET | `/api/v1/analytics/leads` | Métricas de Leads y Pipeline |
| GET | `/api/v1/analytics/conversations` | Métricas de Conversaciones |
| GET | `/api/v1/analytics/agents` | Métricas de Agentes IA |
| GET | `/api/v1/analytics/workflows` | Métricas de Workflows |
| GET | `/api/v1/analytics/revenue` | Desglose de ingresos (real vs simulado, afiliado vs directo) |

## 4. Consultas soportadas

### 4.1 Nichos investigados
```sql
SELECT count(*) FROM market_research WHERE workspace_id = ? AND status = 'completed'
SELECT niche_category, count(*) FROM market_research GROUP BY niche_category
```

### 4.2 Productos evaluados
```sql
SELECT count(*) FROM product_evaluations WHERE workspace_id = ?
SELECT recommendation, count(*) FROM product_evaluations GROUP BY recommendation
```

### 4.3 Ofertas activas
```sql
SELECT count(*) FROM offers WHERE workspace_id = ? AND status = 'active'
SELECT offer_type, count(*) FROM offers WHERE workspace_id = ? GROUP BY offer_type
```

### 4.4 Campañas
```sql
SELECT status, count(*) FROM campaigns WHERE workspace_id = ? GROUP BY status
SELECT channel, sum(converted_count) FROM campaigns WHERE workspace_id = ? GROUP BY channel
```

### 4.5 Clics
```sql
SELECT sum(clicks_count) FROM offers WHERE workspace_id = ?
SELECT offer_id, clicks_count FROM offers WHERE workspace_id = ? ORDER BY clicks_count DESC LIMIT 10
```

### 4.6 Leads
```sql
SELECT status, count(*) FROM leads WHERE workspace_id = ? GROUP BY status
SELECT pipeline_stage, count(*) FROM leads WHERE workspace_id = ? GROUP BY pipeline_stage
SELECT source, count(*) FROM leads WHERE workspace_id = ? GROUP BY source
```

### 4.7 Conversiones verificadas
```sql
SELECT count(*) FROM conversions WHERE workspace_id = ? AND status = 'verified'
SELECT sum(commission_amount) FROM conversions WHERE workspace_id = ? AND commission_verified = true
SELECT verification_source, count(*) FROM conversions WHERE workspace_id = ? AND status = 'verified' GROUP BY verification_source
```

### 4.8 Comisiones confirmadas
```sql
SELECT sum(commissions_verified) FROM offers WHERE workspace_id = ?
SELECT offer_type, sum(commissions_verified) FROM offers WHERE workspace_id = ? GROUP BY offer_type
```

### 4.9 Rendimiento de agentes
```sql
SELECT count(*) FROM agent_tasks WHERE workspace_id = ? AND status = 'completed'
SELECT agent_type, avg(latency_ms) FROM agent_tasks WHERE workspace_id = ? GROUP BY agent_type
```

### 4.10 Rendimiento de workflows
```sql
SELECT count(*) FROM workflow_executions WHERE workspace_id = ? AND status = 'completed'
SELECT workflow_id, avg(duration_seconds) FROM workflow_executions WHERE workspace_id = ? GROUP BY workflow_id
```

## 5. Separación estricta: Real vs Simulado

### En eventos (AnalyticsEvent)
```python
# Evento real (desde API real)
AnalyticsEvent(
    event_type="conversion_verified",
    entity_type="offer",
    entity_id=offer_id,
    workspace_id=workspace_id,
    properties={"amount": 1000, "commission": 150, "source": "awin"},
    is_simulated=False
)

# Evento simulado (desde mock data o tests)
AnalyticsEvent(
    event_type="conversion_verified",
    entity_type="offer",
    entity_id=offer_id,
    workspace_id=workspace_id,
    properties={"amount": 1000, "commission": 150, "source": "awin"},
    is_simulated=True,
    simulation_source="mock_data"
)
```

### En reportes (regla de presentación)
```
┌─────────────────────────────────────────────────────────────────┐
│                    REPORTE DE INGRESOS                          │
├──────────────────┬──────────────┬──────────────┬────────────────┤
│ Concepto         │ Real (MXN)   │ Simulado     │ Total          │
├──────────────────┼──────────────┼──────────────┼────────────────┤
│ Comisiones Afil. │ 45,230.00    │ 12,000.00    │ 57,230.00*     │
│ Ventas Directas  │ 0.00         │ 8,500.00     │ 8,500.00*      │
├──────────────────┼──────────────┼──────────────┼────────────────┤
│ TOTAL            │ 45,230.00    │ 20,500.00    │ 65,730.00      │
└──────────────────┴──────────────┴──────────────┴────────────────┘
* Columnas separadas. NO sumar real + simulado para decisiones.
```

### En frontend (indicadores visuales)
- Badge 🟢 "Dato real" / 🟡 "Dato simulado" en cada KPI
- Toggle "Mostrar solo datos reales" en dashboard
- Tooltip en métricas simuladas: "Proveniente de mockData.ts / datos de prueba"

## 6. Frontend (Pendiente)

**Páginas enrutadas:**
- `/analytics` — Dashboard analítico con gráficos (recharts)
- `/analytics/market` — Nichos, oportunidades, tendencias
- `/analytics/products` — Productos, evaluaciones, comisiones
- `/analytics/sales` — Ofertas, clics, conversiones, revenue
- `/analytics/pipeline` — Leads, funnel, forecast
- `/analytics/agents` — Tasks, latencia, success rate
- `/analytics/workflows` — Ejecuciones, cuellos de botella

**Componentes disponibles:**
- `src/components/charts/` — LineChart, AreaChart, BarChart, PieChart, FunnelChart
- `src/components/ui/` — KpiCard, InsightCard, DataTable, DetailDrawer

## 7. Tests

- No hay tests específicos para analytics en `backend/tests/`
- Endpoints montados pero requieren tests de integración

## 8. Checklist de aceptación Fase F

- [x] Consultar nichos investigados (count, por categoría, status)
- [x] Consultar productos evaluados (count, por recommendation, score)
- [x] Consultar ofertas activas (count, por tipo, estado)
- [x] Consultar campañas (count, por status, canal, converted)
- [x] Consultar clics (total, top ofertas, por oferta)
- [x] Consultar leads (count, por status, source, stage)
- [x] Consultar conversiones verificadas (count, comisión verificada, por fuente)
- [x] Consultar comisiones confirmadas (suma, por tipo oferta)
- [x] Consultar rendimiento agentes (tasks, latencia, éxito)
- [x] Consultar rendimiento workflows (ejecuciones, duración, éxito)
- [x] No mezclar métricas reales con simuladas (is_simulated flag)
- [x] No presentar comisiones pendientes como ingresos confirmados
- [x] Separación afiliados vs directo en revenue
- [ ] Frontend dashboard analítico
- [ ] Tests automatizados

## 9. Limitaciones conocidas

1. **No hay job de agregación diaria**: `MetricSnapshot` modelo existe pero sin cron job que lo popule
2. **Event sourcing parcial**: `AnalyticsEvent` se crea en algunos endpoints pero no en todos
3. **Tiempo real limitado**: Consultas son agregaciones SQL en vivo; no hay cache/OLAP
4. **Frontend pendiente**: Páginas enrutadas sin UI
5. **Exportación no implementada**: No hay CSV/PDF export en endpoints

---

**Clasificación:** IMPLEMENTADA_NO_VERIFICADA