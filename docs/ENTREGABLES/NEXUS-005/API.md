# API Reference — NEXUS-005

**Fecha:** 2026-12-15  
**Base URL:** `http://localhost:8000/api/v1`  
**Autenticación:** JWT Bearer Token

## 1. Autenticación

### POST `/auth/register`
Registra usuario y workspace.
```json
Request:
{
  "email": "user@ejemplo.com",
  "password": "clave123",
  "full_name": "Usuario Ejemplo",
  "workspace_slug": "ws-ejemplo"
}

Response 201:
{
  "user": {...},
  "workspace": {...}
}
```

### POST `/auth/login` (form-data)
Login con OAuth2 password flow.
```
username: user@ejemplo.com
password: clave123

Response 200:
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### GET `/auth/me`
Usuario actual (requiere Authorization: Bearer <token>).

---

## 2. Market Intelligence (Fase A)

### POST `/market/research`
Crear investigación.
```json
Request:
{
  "title": "Investigación nicho gaming",
  "objective": "Evaluar demanda accesorios gaming México",
  "niche_category": "gaming",
  "subcategory": "accesorios",
  "source_type": "automatic",
  "source_name": "Google Trends",
  "source_url": "https://trends.google.com",
  "source_data": {"region": "MX", "period": "12m"},
  "findings": {"trend": "up", "interest_score": 65},
  "confidence_score": 0.75,
  "declared_search_volume": 5000,
  "declared_demand_score": 70.0
}

Response 201: MarketResearch object
```

### GET `/market/research`
Listar investigaciones.
```
Query params: status, niche_category, source_type, limit (default 50)
Response 200: [MarketResearch]
```

### GET `/market/research/{id}`
Obtener investigación.

### PATCH `/market/research/{id}`
Completar/actualizar investigación.
```json
Request:
{
  "findings": {"conclusion": "demanda alta"},
  "confidence_score": 0.85,
  "status": "completed"
}
```

### POST `/market/research/{id}/opportunity`
Vincular a oportunidad de mercado.
```json
Request: {"opportunity_id": "uuid"}
```

---

## 3. Product Discovery (Fase B)

### Redes de afiliación

#### POST `/market/networks`
```json
Request:
{
  "name": "awin",
  "display_name": "Awin",
  "network_type": "cps",
  "api_base_url": "https://api.awin.com",
  "default_commission_rate": 5.0,
  "currency": "MXN",
  "is_sandbox": true
}
```

#### GET `/market/networks`
Listar redes. Query: `is_active`, `limit`.

#### GET `/market/networks/{id}`

### Productos

#### POST `/market/products`
```json
Request:
{
  "name": "Teclado Mecánico RGB",
  "network_id": "uuid",
  "category": "Tecnología",
  "price": 129.99,
  "commission_rate": 15.0,
  "slug": "teclado-mecanico-rgb",
  "description": "Teclado con switches azules...",
  "currency": "MXN",
  "status": "active",
  "affiliate_url": "https://awin.com/track?id=123",
  "commission_type": "percentage"
}
```

#### GET `/market/products`
Query: `category`, `network_id`, `status`, `min_commission`, `limit`.

#### GET `/market/products/{id}`

#### POST `/market/products/{id}/evaluate`
```json
Request:
{
  "evaluator_type": "ai",
  "overall_score": 85.0,
  "recommendation": "promote",
  "confidence": 0.9
}
```

---

## 4. Ofertas y Motor de Ventas (Fase C)

### Ofertas

#### POST `/offers`
```json
Request:
{
  "name": "Oferta Teclado Gaming",
  "offer_type": "affiliate",
  "description": "Promoción lanzamiento",
  "product_id": "uuid",
  "destination_url": "https://tienda.com/teclado",
  "affiliate_link": "https://awin.com/track?id=123&subid=nexus",
  "commission_rate": 15.0,
  "commission_type": "percentage",
  "commission_fixed": null,
  "allowed_countries": ["MX"],
  "restricted_countries": [],
  "start_date": "2026-01-01T00:00:00",
  "end_date": "2026-12-31T23:59:59",
  "campaign_id": "uuid"
}
```

#### GET `/offers`
Query: `status`, `offer_type`, `campaign_id`, `limit`.

#### GET `/offers/{id}`

#### PATCH `/offers/{id}`
```json
Request: {"status": "active", "commission_rate": 18.0}
```

#### POST `/offers/{id}/click`
Registra clic (incrementa `clicks_count`).

### Conversiones

#### POST `/offers/conversions`
```json
Request:
{
  "offer_id": "uuid",
  "amount": 200.0,
  "currency": "MXN",
  "commission_amount": 30.0,
  "reference_id": "click-123",
  "external_transaction_id": "awin-txn-456",
  "verification_source": "awin",
  "verification_evidence": {"transaction_id": "awin-txn-456", "screenshot_url": "..."},
  "status": "pending",
  "lead_id": "uuid"
}
```

#### GET `/offers/conversions`

#### POST `/offers/conversions/{id}/verify`
Verifica conversión (PENDING → VERIFIED, actualiza métricas de oferta).

---

## 5. Sales, CRM, Campañas (Fase D/E)

### Campañas

#### GET `/sales/campaigns`
Paginado: `page`, `page_size`. Filtros: `status`, `channel`.

#### POST `/sales/campaigns`
```json
Request:
{
  "name": "Black Friday 2026",
  "slug": "black-friday-2026",
  "description": "Campaña anual",
  "channel": "affiliate",
  "campaign_type": "promotional",
  "status": "draft",
  "starts_at": "2026-11-25T00:00:00",
  "ends_at": "2026-11-30T23:59:59",
  "budget": 50000,
  "currency": "MXN",
  "target_audience": {"interests": ["gaming", "tech"]},
  "target_products": ["uuid1", "uuid2"],
  "utm_parameters": {"utm_source": "newsletter", "utm_medium": "email"}
}
```

#### GET/PATCH/DELETE `/sales/campaigns/{id}`

### Landing Pages

#### GET `/sales/landing-pages`
Query: `page`, `page_size`, `status`, `campaign_id`.

#### POST `/sales/landing-pages`
```json
Request:
{
  "name": "LP Teclados Gaming",
  "slug": "teclados-gaming",
  "title": "Mejores Teclados Gaming 2026",
  "description": "Compara y compra",
  "json_content": {...},  // Ver schema en LANDING_PAGES.md
  "html_content": "<html>...",
  "meta_title": "Teclados Gaming",
  "meta_description": "Comparativa...",
  "tracking_code": "<!-- GA GTM -->",
  "utm_parameters": {"utm_source": "campaign"},
  "status": "draft",
  "campaign_id": "uuid",
  "product_id": "uuid"
}
```

#### GET/PATCH/DELETE `/sales/landing-pages/{id}`

### Leads

#### GET `/sales/leads`
Paginado. Filtros: `status`, `source`, `pipeline_stage`, `assigned_to`, `search`.

#### POST `/sales/leads`
```json
Request:
{
  "email": "lead@ejemplo.com",
  "phone": "+525512345678",
  "full_name": "Juan Pérez",
  "company": "Empresa SA",
  "source": "landing_page",
  "source_detail": "LP Teclados Gaming",
  "utm_source": "google",
  "utm_medium": "cpc",
  "utm_campaign": "black-friday",
  "referrer_url": "https://google.com/search?q=teclado+gaming",
  "landing_page_url": "https://nexus.com/lp/teclados-gaming",
  "tracking_id": "track-abc123",
  "consent_marketing": true,
  "consent_communications": true,
  "campaign_id": "uuid",
  "landing_page_id": "uuid"
}
```

#### GET/PATCH/DELETE `/sales/leads/{id}`

### Contactos

#### GET/POST/PATCH/DELETE `/sales/contacts`

---

## 6. Conversaciones (Fase E)

### Conversaciones

#### GET `/conversations`
Paginado. Filtros: `status`, `channel`, `assigned_agent_id`, `search`.

#### POST `/conversations`
```json
Request:
{
  "channel": "web_chat",
  "contact_id": "uuid",
  "lead_id": "uuid",
  "subject": "Consulta sobre teclado",
  "priority": "normal",
  "chatbot_id": "uuid"
}
```

#### GET/PATCH `/conversations/{id}`

#### POST `/conversations/{id}/messages`
```json
Request:
{
  "type": "text",
  "direction": "outbound",
  "content": "Hola, ¿en qué puedo ayudarte?",
  "sender_type": "user"
}
```

#### POST `/conversations/{id}/assign`
```json
Request: {"agent_id": "uuid"}
```

#### POST `/conversations/{id}/close`

#### POST `/conversations/{id}/handoff`

### Chatbots

#### GET/POST/PATCH `/conversations/chatbots`
```json
Request (POST):
{
  "name": "Soporte Gaming",
  "slug": "soporte-gaming",
  "system_prompt": "Eres un experto en hardware gaming...",
  "welcome_message": "¡Hola! ¿Buscas teclado o mouse?",
  "model": "qwen3.5:9b",
  "enable_rag": true,
  "handoff_keywords": ["humano", "agente", "queja"],
  "enabled_channels": ["web_chat", "whatsapp"]
}
```

#### POST `/conversations/chatbots/{id}/train`

---

## 7. Analytics (Fase F)

### GET `/analytics/overview`
KPIs generales del workspace.

### GET `/analytics/market`
Nichos, oportunidades, tendencias.

### GET `/analytics/products`
Productos, evaluaciones, comisiones.

### GET `/analytics/offers`
Ofertas, clics, conversiones, revenue.

### GET `/analytics/campaigns`
Campañas, performance por canal.

### GET `/analytics/leads`
Leads, pipeline, funnel, forecast.

### GET `/analytics/conversations`
Volumen, SLA, satisfacción, resolución.

### GET `/analytics/agents`
Tasks, latencia, success rate.

### GET `/analytics/workflows`
Ejecuciones, duración, cuellos de botella.

### GET `/analytics/revenue`
Desglose: real vs simulado, afiliado vs directo.

---

## 8. Agentes y Workflows (Fase H)

### Agentes

#### GET/POST/PATCH `/agents`
```json
Request (POST):
{
  "name": "Research Agent",
  "slug": "research-agent",
  "agent_type": "research",
  "system_prompt": "Eres un analista de mercados...",
  "model": "qwen3.5:9b",
  "capabilities": ["market_research", "trend_analysis"]
}
```

#### POST `/agents/{id}/execute`
```json
Request:
{
  "capability": "market_research",
  "input_data": {"niche_category": "gaming", "region": "MX"}
}
```

#### GET `/agents/{id}/tasks`

### Workflows

#### GET/POST/PATCH `/workflows`
```json
Request (POST):
{
  "name": "Comercial Estándar",
  "slug": "comercial-estandar",
  "definition": {
    "nodes": [
      {"id": "1", "type": "agent_task", "config": {"agent": "research-agent", "capability": "market_research"}},
      {"id": "2", "type": "human_approval", "config": {"approvers": ["manager"]}},
      {"id": "3", "type": "agent_task", "config": {"agent": "product-agent", "capability": "product_discovery"}}
    ],
    "edges": [{"source": "1", "target": "2"}, {"source": "2", "target": "3"}]
  }
}
```

#### POST `/workflows/{id}/execute`
```json
Request: {"input_data": {"niche_category": "gaming"}}
```

#### GET/POST `/workflows/executions/{id}/retry|cancel`

### Aprobaciones

#### GET/POST `/approvals`
```json
Request (POST):
{
  "title": "Activar Oferta Black Friday",
  "type": "offer_activation",
  "resource_type": "offer",
  "resource_id": "uuid",
  "approvers": ["uuid-manager"],
  "payload": {"offer_id": "uuid", "action": "activate"}
}
```

#### POST `/approvals/{id}/approve`
```json
Request: {"comments": "Aprobado por gerente"}
```

#### POST `/approvals/{id}/reject`
```json
Request: {"reason": "Comisión muy baja"}
```

---

## 9. Pagos e Integraciones

### Pagos (Pey/CoDi - Infraestructura)

#### GET/POST `/payments`
```json
Request (POST):
{
  "amount": 1000.0,
  "currency": "MXN",
  "description": "Pedido #1234",
  "payment_method": "pey",
  "return_url": "https://nexus.com/checkout/success",
  "webhook_url": "https://nexus.com/api/v1/webhooks/pey"
}
```

### Webhooks genéricos

#### POST `/webhooks`
Recibe eventos de cualquier fuente.
```json
Request:
{
  "source": "awin",
  "event_type": "conversion",
  "payload": {...},
  "signature": "sha256=..."
}
```

#### GET `/webhooks/events`
Listar eventos recibidos.

---

## 10. Usuarios y Workspaces

### GET/POST/PATCH `/users`
### GET/POST/PATCH `/workspaces`

---

## 11. Ollama (Delegación IA)

### GET `/ollama/health`
Health check Ollama.

### POST `/ollama/generate`
```json
Request:
{
  "model": "qwen3.5:9b",
  "prompt": "Analiza este nicho...",
  "temperature": 0.7,
  "max_tokens": 2048
}
```

---

## 12. Códigos de error comunes

| Código | Significado |
|--------|-------------|
| 400 | Bad Request (validación fallida) |
| 401 | Unauthorized (token inválido/expirado) |
| 403 | Forbidden (sin permisos/rol) |
| 404 | Not Found (recurso no existe en workspace) |
| 409 | Conflict (slug duplicado, email duplicado) |
| 422 | Unprocessable Entity (validación Pydantic) |
| 500 | Internal Server Error |

---

## 13. Rate Limiting

No implementado en NEXUS-005. Pendiente para producción.

---

## 14. Versionado

API versionada en URL: `/api/v1/`. Cambios breaking requieren `/api/v2/`.

---

## 15. OpenAPI/Swagger

Disponible en: `http://localhost:8000/docs` (Swagger UI)  
`http://localhost:8000/redoc` (ReDoc)

---

**Nota:** Esta referencia refleja endpoints montados y funcionales al cierre de NEXUS-005. Endpoints definidos pero no montados no se listan.