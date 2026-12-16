# Landing Pages y Embudos — NEXUS-005 Fase D

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_NO_VERIFICADA (modelos y endpoints listos, frontend pendiente)

## 1. Resumen

El sistema de **Landing Pages y Embudos** permite crear páginas de aterrizaje, asociarlas a ofertas/campañas, capturar leads mediante formularios, y trackear eventos de conversión. Respeta el design system existente (Tailwind + componentes React).

## 2. Modelo de datos

### Campaign (app/models/sales.py)
```python
class Campaign(BaseModel):
    name: str
    slug: str (unique)
    description: str | None
    
    # Tipo y canal
    channel: CampaignChannel              # EMAIL | SMS | WHATSAPP | PUSH | SOCIAL | DISPLAY | SEARCH | AFFILIATE | DIRECT
    campaign_type: str                    # promotional | transactional | nurture | etc.
    
    # Estado y calendario
    status: CampaignStatus                # DRAFT | SCHEDULED | ACTIVE | PAUSED | COMPLETED | ARCHIVED
    starts_at: datetime | None
    ends_at: datetime | None
    timezone: str                         # America/Mexico_City
    
    # Presupuesto
    budget: float | None
    spent: float
    currency: str
    
    # Targeting
    target_audience: dict                 # JSON: demographics, interests, behaviors
    target_products: list[UUID]           # Productos promocionados
    
    # Contenido
    subject: str | None                   # Email subject
    preview_text: str | None
    content: str | None                   # HTML/content
    template_id: str | None
    
    # Tracking
    tracking_domain: str | None
    utm_parameters: dict                  # UTM automáticos
    
    # Métricas
    sent_count: int
    delivered_count: int
    opened_count: int
    clicked_count: int
    converted_count: int
    revenue: float
    
    # Relaciones
    workspace_id: UUID
    created_by_id: UUID
    leads: list[Lead]                     # Back-ref
    landing_pages: list[LandingPage]
    offers: list[Offer]
```

### CampaignChannel (Enum)
| Valor | Uso |
|-------|-----|
| `email` | Email marketing |
| `sms` | SMS marketing |
| `whatsapp` | WhatsApp Business |
| `push` | Push notifications |
| `social` | Social media ads |
| `display` | Display advertising |
| `search` | Search advertising |
| `affiliate` | Tráfico afiliado |
| `direct` | Tráfico directo |

### CampaignStatus (Enum)
| Valor | Significado |
|-------|-------------|
| `draft` | Borrador |
| `scheduled` | Programada |
| `active` | En ejecución |
| `paused` | Pausada |
| `completed` | Finalizada |
| `archived` | Archivada |

### LandingPage (app/models/sales.py)
```python
class LandingPage(BaseModel):
    name: str
    slug: str (unique)
    title: str
    description: str | None
    
    # Contenido
    html_content: str | None              # HTML renderizado
    json_content: dict                    # Contenido estructurado para builder
    css_custom: str | None                # CSS personalizado
    js_custom: str | None                 # JS personalizado
    
    # SEO
    meta_title: str | None
    meta_description: str | None
    meta_keywords: list[str]
    og_image_url: str | None
    
    # Tracking
    tracking_code: str | None             # GTM, GA, FB Pixel, etc.
    utm_parameters: dict                  # UTM heredados de campaña
    
    # Estado y publicación
    status: LandingPageStatus             # DRAFT | PUBLISHED | UNPUBLISHED | ARCHIVED
    published_at: datetime | None
    published_url: str | None             # URL pública generada
    custom_domain: str | None             # Dominio personalizado (futuro)
    
    # A/B Testing
    is_variant: bool
    parent_page_id: UUID | None
    traffic_percentage: int               # % tráfico a esta variante
    
    # Métricas
    views: int
    unique_visitors: int
    conversions: int
    conversion_rate: float
    
    # Relaciones
    workspace_id: UUID
    campaign_id: UUID | None
    product_id: UUID | None               # Producto principal
    leads: list[Lead]                     # Leads capturados
    variants: list[LandingPage]           # Variantes A/B
```

### LandingPageStatus (Enum)
| Valor | Significado |
|-------|-------------|
| `draft` | Borrador, no público |
| `published` | Público, accesible via URL |
| `unpublished` | Despublicado manualmente |
| `archived` | Archivado |

### Lead (app/models/sales.py) — Captura desde Landing Page
```python
class Lead(BaseModel):
    # Identificación
    email: str (indexed)
    phone: str | None
    full_name: str | None
    company: str | None
    position: str | None
    
    # Fuente y atribución
    source: LeadSource                    # LANDING_PAGE | ORGANIC | PAID_SEARCH | etc.
    source_detail: str | None             # Nombre campaña, keyword, etc.
    utm_source: str | None
    utm_medium: str | None
    utm_campaign: str | None
    utm_content: str | None
    utm_term: str | None
    referrer_url: str | None
    landing_page_url: str | None
    
    # Tracking
    tracking_id: str | None               # Para atribución post-click
    fingerprint: str | None               # Browser fingerprint
    ip_address: str | None
    
    # Calificación
    status: LeadStatus                    # NEW | CONTACTED | QUALIFIED | UNQUALIFIED | CONVERTED | LOST
    score: int                            # 0-100
    pipeline_stage: PipelineStage         # NEW | CONTACTED | QUALIFIED | PROPOSAL | NEGOTIATION | CLOSED_WON | CLOSED_LOST
    estimated_value: float | None
    currency: str
    
    # Interés en producto
    interested_product_id: UUID | None
    interested_category: str | None
    
    # Consentimiento (RGPD/LOPD)
    consent_marketing: bool = False
    consent_communications: bool = False
    consent_timestamp: datetime | None
    consent_ip: str | None
    
    # Asignación
    assigned_to: UUID | None              # User (agente)
    assigned_at: datetime | None
    
    # Timeline
    first_contact_at: datetime | None
    last_activity_at: datetime | None
    converted_at: datetime | None
    lost_at: datetime | None
    lost_reason: str | None
    
    # Metadata
    notes: str | None
    tags: list[str]
    custom_fields: dict
    
    # Relaciones
    workspace_id: UUID
    campaign_id: UUID | None
    landing_page_id: UUID | None          # Lead capturado desde esta LP
    conversations: list[Conversation]
```

## 3. Endpoints API (app/api/v1/endpoints/sales.py)

### Campañas
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/sales/campaigns` | Listar campañas (paginado, filtros) |
| POST | `/api/v1/sales/campaigns` | Crear campaña |
| GET | `/api/v1/sales/campaigns/{id}` | Obtener campaña |
| PATCH | `/api/v1/sales/campaigns/{id}` | Actualizar campaña |
| DELETE | `/api/v1/sales/campaigns/{id}` | Eliminar campaña (soft) |

### Landing Pages
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/sales/landing-pages` | Listar LPs (paginado, filtros) |
| POST | `/api/v1/sales/landing-pages` | Crear landing page |
| GET | `/api/v1/sales/landing-pages/{id}` | Obtener LP |
| PATCH | `/api/v1/sales/landing-pages/{id}` | Actualizar LP (incluye json_content) |
| DELETE | `/api/v1/sales/landing-pages/{id}` | Eliminar LP (soft) |

### Leads
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/sales/leads` | Listar leads (paginado, filtros: status, source, stage, assigned) |
| POST | `/api/v1/sales/leads` | Crear lead (captura desde LP, formulario, manual) |
| GET | `/api/v1/sales/leads/{id}` | Obtener lead |
| PATCH | `/api/v1/sales/leads/{id}` | Actualizar lead (status, score, stage, assigned) |
| DELETE | `/api/v1/sales/leads/{id}` | Eliminar lead (soft) |

## 4. Flujo de captura de leads

```
1. Usuario llega a Landing Page (via Campaign UTM o directo)
   ├─ LP registra view (views++)
   ├─ UTM parameters heredados de Campaign o URL
   
2. Usuario completa formulario
   ├─ POST /api/v1/sales/leads con:
   │   ├─ email, full_name, phone, company, etc.
   │   ├─ source=LANDING_PAGE
   │   ├─ utm_* heredados
   │   ├─ landing_page_url, referrer_url
   │   ├─ consent_marketing, consent_communications
   │   └─ landing_page_id (FK)
   ├─ Lead creado con status=NEW, score=0
   ├─ LP: conversions++, conversion_rate recalculado
   ├─ Campaign: converted_count++ (si linked)
   
3. Asignación y seguimiento
   ├─ Asignar a agente (assigned_to)
   ├─ Cambiar status: NEW → CONTACTED → QUALIFIED
   ├─ Registrar actividades (notes, tags)
   └─ Conversión: status=CONVERTED, converted_at=now
```

## 5. Formularios de captura (Frontend)

El `json_content` de `LandingPage` define la estructura del formulario:

```json
{
  "sections": [
    {
      "type": "hero",
      "title": "Descubre los mejores teclados gaming",
      "subtitle": "Compara precios y comisiones en un solo lugar",
      "cta": { "text": "Ver ofertas", "action": "scroll_to_offers" }
    },
    {
      "type": "form",
      "fields": [
        { "name": "email", "type": "email", "label": "Email", "required": true },
        { "name": "full_name", "type": "text", "label": "Nombre", "required": true },
        { "name": "phone", "type": "tel", "label": "WhatsApp", "required": false },
        { "name": "consent_marketing", "type": "checkbox", "label": "Acepto recibir ofertas", "required": true },
        { "name": "consent_communications", "type": "checkbox", "label": "Acepto contacto comercial", "required": true }
      ],
      "submit_action": "api:/sales/leads",
      "success_message": "¡Gracias! Te contactaremos pronto."
    },
    {
      "type": "offers_grid",
      "source": "campaign_target_products",
      "max_items": 6
    }
  ]
}
```

## 6. Seguimiento de eventos (Tracking)

| Evento | Dónde se registra | Métricas actualizadas |
|--------|-------------------|----------------------|
| `page_view` | LandingPage.views++ | views, unique_visitors |
| `form_submit` | Lead creado | LP.conversions++, LP.conversion_rate |
| `form_submit` | Campaign.converted_count++ | (si campaign_id en lead) |
| `offer_click` | Offer.clicks_count++ | (via /offers/{id}/click) |
| `conversion` | Conversion creado | Offer.conversions_count++, revenue, commissions_verified |

## 7. A/B Testing

```python
# LandingPage variante
parent_page_id = UUID de LP original
is_variant = True
traffic_percentage = 50  # 50% tráfico a variante

# Lógica de routing (pendiente implementación en frontend):
# - Cookie/Session para consistencia
# - Header x-ab-test: variant|control
# - Métricas separadas por variante
```

## 8. Frontend (Pendiente - Estado actual)

**Páginas enrutadas pero sin implementación completa:**
- `/campaigns` — Listado y creación de campañas
- `/landing-pages` — Builder visual (json_content editor)
- `/landing-pages/{slug}` — Vista pública de LP (rendido server-side o SPA)
- `/sales/pipeline` — Kanban de leads por stage

**Componentes disponibles para builder:**
- `src/components/ui/` — Button, DataTable, DetailDrawer, StatusBadge, KpiCard, InsightCard
- `src/components/charts/` — LineChart, AreaChart, BarChart, PieChart, FunnelChart
- Design system: Tailwind 4, Instrument Sans, Material Symbols

**Nota:** No se publica automáticamente en servicios externos (no hay deploy a Netlify/Vercel/Firebase). `published_url` es ruta interna `/lp/{slug}`.

## 9. Tests

- No hay tests específicos para sales/landing_pages en `backend/tests/` (solo tests de ofertas, productos, mercado)
- Los modelos y endpoints existen pero requieren tests de integración

## 10. Checklist de aceptación Fase D

- [x] Registro de landing pages (modelo + CRUD endpoints)
- [x] Asociación con ofertas (campaign_id, product_id)
- [x] Formularios de captación (json_content schema, Lead source=LANDING_PAGE)
- [x] Captura de leads (POST /sales/leads con UTM, consentimiento)
- [x] Estados del embudo (LeadStatus + PipelineStage)
- [x] Seguimiento de eventos (views, conversions, tracking_code)
- [x] Métricas de conversión (LP.conversion_rate, Campaign.converted_count)
- [x] Respeta design system existente (Tailwind, componentes UI)
- [x] Componentes reutilizables (json_content schema)
- [x] Responsive (Tailwind breakpoints)
- [x] No publicación automática en servicios externos
- [ ] Builder visual frontend (editor json_content)
- [ ] Vista pública de LP (`/lp/{slug}`)
- [ ] Tests automatizados

## 11. Limitaciones conocidas

1. **Builder visual no implementado**: `json_content` se edita manualmente (JSON) o via API
2. **No hay renderizado server-side**: La vista pública `/lp/{slug}` requiere SPA routing + data fetching
3. **A/B testing solo modelo**: Lógica de routing de tráfico no implementada
4. **No hay plantillas predefinidas**: `template_id` campo existe pero sin catálogo
5. **Tracking limitado**: `tracking_code` campo para GTM/GA pero sin inyección automática

---

**Clasificación:** IMPLEMENTADA_NO_VERIFICADA