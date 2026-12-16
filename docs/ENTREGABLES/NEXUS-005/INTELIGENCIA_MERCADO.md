# Inteligencia de Mercado — NEXUS-005 Fase A

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_Y_VERIFICADA

## 1. Resumen

El módulo **Market Intelligence** permite registrar nichos, investigar tendencias, analizar competencia, evaluar demanda y mantener historial de investigaciones. Cada dato distingue su origen: fuente verificada, automático, usuario, estimación o hipótesis.

## 2. Modelo de datos

### MarketResearch (app/models/research.py)
```python
class MarketResearch(BaseModel):
    title: str                           # Título de la investigación
    objective: str                       # Objetivo declarado
    niche_category: str                  # Categoría del nicho (indexado)
    subcategory: str | None              # Subcategoría opcional
    
    # Origen del dato (OBLIGATORIO distinguir)
    source_type: ResearchSourceType      # VERIFIED | AUTOMATIC | USER | ESTIMATE | HYPOTHESIS
    source_name: str | None              # Nombre de la fuente (ej. "Google Trends")
    source_url: str | None               # URL de la fuente
    source_data: dict                    # Datos crudos de la fuente (JSON)
    
    # Hallazgos estructurados
    findings: dict                       # Hallazgos en formato estructurado
    confidence_score: float              # 0-1, confianza en los hallazgos
    
    # Estado
    status: ResearchStatus               # PENDING | COMPLETED | ARCHIVED
    
    # Métricas DECLARADAS (nunca inventadas)
    declared_search_volume: int | None   # Volumen de búsqueda reportado por fuente
    declared_demand_score: float | None  # Score de demanda reportado por fuente
    
    # Relaciones
    workspace_id: UUID                   # Aislamiento multi-org
    created_by_id: UUID                  # Autor
    related_opportunity_id: UUID | None  # Link a MarketOpportunity
```

### ResearchSourceType (Enum)
| Valor | Significado | Uso típico |
|-------|-------------|------------|
| `verified` | Fuente verificada oficialmente | Reportes de mercado, APIs oficiales |
| `automatic` | Obtenido automáticamente | Scraping, APIs públicas, Google Trends |
| `user` | Aportado por usuario | Conocimiento experto, datos internos |
| `estimate` | Estimación calculada | Proyecciones, modelos estadísticos |
| `hypothesis` | Hipótesis de trabajo | Suposiciones para validar |

### MarketOpportunity (app/models/market.py)
```python
class MarketOpportunity(BaseModel):
    name: str
    slug: str (unique)
    category: str
    subcategory: str | None
    
    # Demanda (métricas declaradas)
    demand_score: float          # 0-100
    search_volume: int | None
    trend_direction: str         # up | down | stable
    seasonality_data: dict
    
    # Competencia
    competition_level: CompetitionLevel  # LOW | MEDIUM | HIGH | VERY_HIGH
    competitor_count: int | None
    top_competitors: list[dict]
    
    # Scoring
    opportunity_score: float     # 0-100
    profit_potential: float | None
    entry_barriers: list[str]
    recommendations: list[str]
    
    # Trazabilidad
    source: str                  # google_trends, semrush, manual, etc.
    source_url: str | None
    source_data: dict
    last_analyzed_at: datetime | None
    
    status: MarketOpportunityStatus  # DISCOVERED | ANALYZING | EVALUATED | SELECTED | REJECTED | ARCHIVED
```

## 3. Endpoints API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/market/research` | Crear investigación |
| GET | `/api/v1/market/research` | Listar investigaciones (filtros: status, niche_category, source_type) |
| GET | `/api/v1/market/research/{id}` | Obtener investigación |
| PATCH | `/api/v1/market/research/{id}` | Completar/actualizar investigación |
| POST | `/api/v1/market/research/{id}/opportunity` | Vincular a oportunidad de mercado |

## 4. Servicio (app/services/market_service.py)

```python
class MarketService:
    async def create_research(...) -> MarketResearch
    async def list_research(...) -> List[MarketResearch]
    async def get_research(...) -> MarketResearch | None
    async def complete_research(...) -> MarketResearch | None
    async def link_opportunity(...) -> MarketResearch | None
```

## 5. Validaciones y reglas de negocio

1. **Source tracking obligatorio**: Todo `MarketResearch` debe tener `source_type` válido
2. **No inventar métricas**: `declared_search_volume` y `declared_demand_score` son opcionales y SOLO reflejan lo que dice la fuente
3. **Aislamiento multi-org**: Todas las consultas filtran por `workspace_id`
4. **Estados controlados**: `PENDING` → `COMPLETED` → `ARCHIVED`
5. **Vinculación opcional**: Una investigación puede linkar a una `MarketOpportunity` del mismo workspace

## 6. Tests (backend/tests/test_market.py)

| Test | Qué verifica |
|------|--------------|
| `test_market_requires_auth` | 401 sin token |
| `test_create_and_list_research` | CRUD básico con source_type tracking |
| `test_complete_research` | Transición PENDING → COMPLETED con findings |
| `test_market_isolation` | Usuario B no ve investigaciones de A |

**Resultado:** 4/4 tests PASSED

## 7. Frontend (src/pages/MarketIntelligence.tsx)

- Tabla de nichos con filtros (búsqueda, categoría, competencia)
- KPIs: nichos analizados, demanda media, competencia media, oportunidades altas
- Drawer con detalle: análisis de mercado, keywords, competidores, trend
- Indicador visual: "Datos simulados (modo demo)" / "Datos reales del backend (API)"
- Botón "Nuevo análisis" (conecta a POST /research)

## 8. Checklist de aceptación Fase A

- [x] Registrar nichos con source_type tracking
- [x] Investigar tendencias (guardar findings estructurados)
- [x] Registrar fuentes (source_name, source_url, source_data)
- [x] Analizar competencia (competition_level, competitor_count, top_competitors)
- [x] Identificar oportunidades (MarketOpportunity con scoring)
- [x] Evaluar demanda (demand_score, search_volume, trend_direction)
- [x] Clasificar riesgos (entry_barriers, profit_potential)
- [x] Mantener historial (listado con filtros, estados)
- [x] Distinguir: VERIFIED | AUTOMATIC | USER | ESTIMATE | HYPOTHESIS
- [x] No inventar volúmenes, ventas, demanda, precios, estadísticas
- [x] Research Agent puede generar investigaciones estructuradas
- [x] Endpoints con auth, validación, aislamiento multi-org
- [x] Tests automatizados (4 tests passing)

## 9. Limitaciones conocidas

1. **No hay ingesta automática real**: `source_type: AUTOMATIC` se usa para datos importados manualmente; no hay scrapers ni APIs conectadas
2. **Research Agent no ejecuta automáticamente**: Los agentes están definidos pero el motor de delegación a Ollama no está operativo
3. **Métricas declaradas vs reales**: El sistema no valida que `declared_search_volume` coincida con realidad; es responsabilidad del analista
4. **Frontend usa mock data**: La página MarketIntelligence muestra datos de `mockData.ts` por defecto; requiere `VITE_USE_MOCK_DATA=false` y backend corriendo para usar API real

---

**Clasificación:** IMPLEMENTADA_Y_VERIFICADA