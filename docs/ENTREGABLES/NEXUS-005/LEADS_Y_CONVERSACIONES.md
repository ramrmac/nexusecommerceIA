# Leads y Conversaciones — NEXUS-005 Fase E

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_NO_VERIFICADA (modelos y endpoints listos, frontend pendiente)

## 1. Resumen

El módulo **Leads y Conversaciones** gestiona el ciclo de vida comercial desde la captura hasta la conversión, incluyendo datos de contacto, consentimiento, historial de interacciones, asignación de agentes y registro de conversaciones multicanal. Prepara adapter para WhatsApp Business Platform.

## 2. Modelo de datos

### Lead (app/models/sales.py) — Resumen
```python
class Lead(BaseModel):
    # Identificación
    email: str (indexed, unique per workspace)
    phone: str | None
    full_name: str | None
    company: str | None
    position: str | None
    
    # Fuente y atribución (UTM completo)
    source: LeadSource
    source_detail: str | None
    utm_source, utm_medium, utm_campaign, utm_content, utm_term: str | None
    referrer_url: str | None
    landing_page_url: str | None
    
    # Tracking técnico
    tracking_id: str | None
    fingerprint: str | None
    ip_address: str | None
    
    # Calificación comercial
    status: LeadStatus
    score: int (0-100)
    pipeline_stage: PipelineStage
    estimated_value: float | None
    currency: str
    
    # Interés
    interested_product_id: UUID | None
    interested_category: str | None
    
    # Consentimiento (OBLIGATORIO para comunicaciones)
    consent_marketing: bool = False
    consent_communications: bool = False
    consent_timestamp: datetime | None
    consent_ip: str | None
    
    # Asignación a agente
    assigned_to: UUID | None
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
    landing_page_id: UUID | None
    conversations: list[Conversation]
```

### LeadSource (Enum)
| Valor | Canal |
|-------|-------|
| `organic` | Búsqueda orgánica |
| `paid_search` | Google Ads, Bing Ads |
| `paid_social` | Meta Ads, LinkedIn Ads |
| `email` | Email marketing |
| `referral` | Referido |
| `direct` | Directo |
| `affiliate` | Link afiliado |
| `whatsapp` | WhatsApp Business |
| `chat_widget` | Chat web |
| `landing_page` | Formulario LP |
| `manual` | Creado manualmente |

### LeadStatus (Enum)
| Valor | Significado | Siguiente típico |
|-------|-------------|------------------|
| `new` | Recién capturado | `contacted` |
| `contacted` | Primer contacto realizado | `qualified` / `unqualified` |
| `qualified` | Calificado como oportunidad | `converted` |
| `unqualified` | No cumple criterios | `lost` |
| `converted` | Convertido en venta | — |
| `lost` | Perdido | — |

### PipelineStage (Enum)
| Valor | Significado |
|-------|-------------|
| `new` | Nuevo |
| `contacted` | Contactado |
| `qualified` | Calificado (MQL/SQL) |
| `proposal` | Propuesta enviada |
| `negotiation` | Negociación |
| `closed_won` | Ganado |
| `closed_lost` | Perdido |

### Contact (app/models/sales.py) — Perfil extendido
```python
class Contact(BaseModel):
    # Básico
    email: str
    phone: str | None
    whatsapp: str | None          # Formato E.164 para WhatsApp
    full_name: str
    avatar_url: str | None
    
    # Empresa
    company: str | None
    position: str | None
    industry: str | None
    company_size: str | None
    company_website: str | None
    
    # Dirección
    address: str | None
    city: str | None
    state: str | None
    country: str | None
    postal_code: str | None
    
    # Redes
    linkedin_url: str | None
    twitter_url: str | None
    
    # Preferencias
    preferred_language: str = "es"
    timezone: str = "America/Mexico_City"
    communication_preferences: dict
    
    # Lifecycle
    lifecycle_stage: str = "subscriber"  # subscriber | lead | mql | sql | opportunity | customer | evangelist
    lead_score: int = 0
    total_conversations: int
    total_orders: int
    total_revenue: float
    
    # Asignación
    owner_id: UUID | None
    
    # Metadata
    tags: list[str]
    custom_fields: dict
    last_activity_at: datetime | None
    
    # Relaciones
    workspace_id: UUID
    lead_id: UUID | None            # Link a Lead origen
```

### Conversation (app/models/conversation.py)
```python
class Conversation(BaseModel):
    # Canal
    channel: ConversationChannel      # WEB_CHAT | WHATSAPP | EMAIL | SMS | INTERNAL
    external_id: str | None           # ID externo (WhatsApp message ID, etc.)
    thread_id: str | None             # Para threading
    
    # Participantes
    contact_id: UUID | None
    lead_id: UUID | None
    user_id: UUID | None              # Agente asignado
    
    # Estado
    status: ConversationStatus        # OPEN | PENDING | IN_PROGRESS | RESOLVED | CLOSED | ESCALATED | BOT_HANDLED
    priority: ConversationPriority    # LOW | NORMAL | HIGH | URGENT
    
    # Contexto
    subject: str | None
    summary: str | None
    tags: list[str]
    
    # Bot/Automatización
    chatbot_id: UUID | None
    is_bot_active: bool = True
    bot_handoff_at: datetime | None
    handoff_reason: str | None
    
    # Métricas
    message_count: int
    agent_message_count: int
    bot_message_count: int
    first_response_at: datetime | None
    resolved_at: datetime | None
    closed_at: datetime | None
    avg_response_time_seconds: int | None
    
    # Satisfacción
    satisfaction_score: int | None    # 1-5
    satisfaction_feedback: str | None
    
    # Metadata
    meta: dict
    custom_fields: dict
    
    # Relaciones
    workspace_id: UUID
    contact: Contact | None
    lead: Lead | None
    assigned_agent: User | None
    chatbot: Chatbot | None
    messages: list[Message]
```

### ConversationChannel (Enum)
| Valor | Descripción |
|-------|-------------|
| `web_chat` | Chat widget web |
| `whatsapp` | WhatsApp Business |
| `email` | Email thread |
| `sms` | SMS |
| `internal` | Notas internas entre agentes |

### ConversationStatus (Enum)
| Valor | Significado |
|-------|-------------|
| `open` | Abierta, sin asignar |
| `pending` | Esperando agente |
| `in_progress` | Agente atendiendo |
| `resolved` | Resuelta |
| `closed` | Cerrada |
| `escalated` | Escalada a supervisor |
| `bot_handled` | Resuelta por bot |

### Message (app/models/conversation.py)
```python
class Message(BaseModel):
    conversation_id: UUID
    
    # Contenido
    type: MessageType                 # TEXT | IMAGE | FILE | AUDIO | VIDEO | LOCATION | CONTACT | TEMPLATE | INTERACTIVE | SYSTEM | BOT_RESPONSE
    direction: MessageDirection       # INBOUND | OUTBOUND
    content: str | None
    media_url: str | None
    media_mime_type: str | None
    media_size: int | None
    
    # Contenido estructurado (botones, listas, etc.)
    structured_content: dict | None
    
    # Remitente
    sender_id: UUID | None
    sender_type: str                  # user | contact | bot | system
    sender_name: str | None
    
    # Estado entrega
    status: MessageStatus             # SENDING | SENT | DELIVERED | READ | FAILED | DELETED
    external_message_id: str | None
    error_message: str | None
    
    # Timestamps
    sent_at: datetime | None
    delivered_at: datetime | None
    read_at: datetime | None
    
    # IA/Procesamiento
    intent: str | None
    intent_confidence: float | None
    entities: dict
    suggested_actions: list[dict]
    is_ai_generated: bool
    
    # Relaciones
    conversation: Conversation
    workspace_id: UUID
```

### MessageType (Enum) — Soporta WhatsApp interactive
| Valor | Uso |
|-------|-----|
| `text` | Texto simple |
| `image` | Imagen |
| `file` | Documento |
| `audio` | Nota de voz |
| `video` | Video |
| `location` | Ubicación |
| `contact` | Contacto vCard |
| `template` | Template WhatsApp aprobado |
| `interactive` | Botones, listas, replies |
| `system` | Evento del sistema |
| `bot_response` | Respuesta generada por IA |

### Chatbot (app/models/conversation.py)
```python
class Chatbot(BaseModel):
    name: str
    slug: str (unique)
    description: str | None
    
    # Configuración IA
    system_prompt: str
    welcome_message: str
    fallback_message: str
    handoff_message: str
    
    # Comportamiento
    max_context_messages: int = 10
    temperature: float = 0.7
    model: str = "qwen3.5:9b"
    enable_rag: bool = True
    rag_collection: str | None
    
    # Reglas de handoff
    handoff_keywords: list[str]           # ["humano", "agente", "queja"]
    handoff_intents: list[str]            # ["complaint", "refund_request"]
    max_bot_messages_before_handoff: int = 5
    business_hours_only: bool = False
    business_hours: dict                  # {"start": "09:00", "end": "18:00", "tz": "America/Mexico_City"}
    
    # Canales habilitados
    enabled_channels: list[str] = ["web_chat"]
    whatsapp_phone_number_id: str | None  # Meta Business Phone Number ID
    
    # Estado
    status: ChatbotStatus                 # ACTIVE | INACTIVE | TRAINING | ERROR | MAINTENANCE
    
    # Métricas
    total_conversations: int
    resolved_by_bot: int
    escalated_to_human: int
    avg_satisfaction: float | None
    
    # Relaciones
    workspace_id: UUID
    conversations: list[Conversation]
```

## 3. Endpoints API

### Leads (app/api/v1/endpoints/sales.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/sales/leads` | Listar (paginado, filtros: status, source, stage, assigned, search) |
| POST | `/api/v1/sales/leads` | Crear lead (con UTM, consentimiento, landing_page_id) |
| GET | `/api/v1/sales/leads/{id}` | Obtener lead |
| PATCH | `/api/v1/sales/leads/{id}` | Actualizar (status, score, stage, assigned, notes) |
| DELETE | `/api/v1/sales/leads/{id}` | Soft delete |

### Contacts (app/api/v1/endpoints/sales.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/sales/contacts` | Listar contactos (paginado, search) |
| POST | `/api/v1/sales/contacts` | Crear contacto (desde lead o manual) |
| GET | `/api/v1/sales/contacts/{id}` | Obtener contacto |
| PATCH | `/api/v1/sales/contacts/{id}` | Actualizar |
| DELETE | `/api/v1/sales/contacts/{id}` | Soft delete |

### Conversations (app/api/v1/endpoints/conversations.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/conversations` | Listar (paginado, filtros: status, channel, assigned, search) |
| POST | `/api/v1/conversations` | Crear conversación |
| GET | `/api/v1/conversations/{id}` | Obtener con mensajes |
| PATCH | `/api/v1/conversations/{id}` | Actualizar (status, priority, assigned_agent, tags) |
| POST | `/api/v1/conversations/{id}/messages` | Enviar mensaje (OUTBOUND) |
| GET | `/api/v1/conversations/{id}/messages` | Listar mensajes |
| POST | `/api/v1/conversations/{id}/assign` | Asignar agente |
| POST | `/api/v1/conversations/{id}/close` | Cerrar conversación |
| POST | `/api/v1/conversations/{id}/handoff` | Handoff bot → humano |

### Chatbots (app/api/v1/endpoints/conversations.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/conversations/chatbots` | Listar chatbots |
| POST | `/api/v1/conversations/chatbots` | Crear chatbot |
| GET | `/api/v1/conversations/chatbots/{id}` | Obtener chatbot |
| PATCH | `/api/v1/conversations/chatbots/{id}` | Actualizar config |
| POST | `/api/v1/conversations/chatbots/{id}/train` | Entrenar (RAG) |

## 4. Adapter WhatsApp Business Platform (Preparado)

### Interfaz (app/integrations/whatsapp_adapter.py - pendiente creación)
```python
class WhatsAppBusinessAdapter:
    """Adapter para WhatsApp Business Platform (Meta)."""
    
    async def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Verifica firma X-Hub-Signature-256."""
    
    async def parse_webhook(self, payload: dict) -> list[IncomingMessage]:
        """Parsea webhook de Meta a mensajes entrantes."""
    
    async def send_message(self, to: str, message: OutgoingMessage) -> MessageResponse:
        """Envía mensaje (text, template, interactive, media)."""
    
    async def send_template(self, to: str, template_name: str, language: str, components: list) -> MessageResponse:
        """Envía template aprobado por Meta."""
    
    async def mark_as_read(self, message_id: str) -> bool:
        """Marca mensaje como leído."""
    
    async def get_media_url(self, media_id: str) -> str:
        """Obtiene URL temporal de media."""
    
    async def setup_webhook(self, webhook_url: str, verify_token: str) -> bool:
        """Configura webhook en Meta (requiere token admin)."""
```

### Modelo de mensajes WhatsApp
```python
class IncomingMessage:
    message_id: str
    from_number: str (E.164)
    timestamp: datetime
    type: MessageType
    content: str | None
    media_id: str | None
    interactive: dict | None          # button_reply, list_reply
    context: dict | None              # replied_to_message_id

class OutgoingMessage:
    to: str (E.164)
    type: MessageType
    text: str | None
    template: TemplateMessage | None
    interactive: InteractiveMessage | None
    media: MediaMessage | None
```

### Estados de implementación
| Componente | Estado |
|------------|--------|
| Modelo Conversation/Message | ✅ Implementado |
| Endpoints CRUD | ✅ Implementado |
| Webhook receiver | 🔴 No implementado (endpoint `/webhooks` genérico existe) |
| Verificación firma Meta | 🔴 No implementado |
| Envío mensajes | 🔴 No implementado (requiere token Meta) |
| Templates aprobados | 🔴 No implementado |
| Media handling | 🔴 No implementado |
| Chatbot WhatsApp | 🔴 No implementado (Chatbot.enabled_channels incluye "whatsapp") |

**Regla:** No enviar mensajes reales. No simular conexión productiva. Distinguir conversaciones de prueba vs reales.

## 5. Frontend (Pendiente)

**Páginas enrutadas:**
- `/leads` — Listado, kanban por stage, detalle
- `/contacts` — CRM contactos
- `/conversations` — Inbox multicanal, asignación, chat
- `/whatsapp` — Placeholder WhatsApp

**Componentes necesarios:**
- Kanban board para leads (PipelineStage columns)
- Conversation thread view (estilo WhatsApp/Web Chat)
- Message composer (text, template selector, interactive builder)
- Chatbot config panel
- Consent management UI

## 6. Tests

- No hay tests específicos para leads/conversations en `backend/tests/`
- Modelos y endpoints existen pero requieren tests de integración

## 7. Checklist de aceptación Fase E

- [x] Gestión de leads (CRUD completo con UTM, consentimiento, scoring)
- [x] Datos de contacto (Contact perfil extendido)
- [x] Consentimiento (marketing, communications, timestamp, IP)
- [x] Historial de interacciones (notes, tags, timeline, activities)
- [x] Estados de seguimiento (LeadStatus + PipelineStage)
- [x] Asignación de agentes (assigned_to, assigned_at)
- [x] Registro de conversaciones (Conversation multicanal)
- [x] Mensajes estructurados (TEXT, INTERACTIVE, TEMPLATE, MEDIA)
- [x] Notas internas (MessageDirection.INBOUND/OUTBOUND, sender_type)
- [x] Próximas acciones (tags, custom_fields, suggested_actions)
- [x] Adapter WhatsApp preparado (interfaz definida)
- [x] No envío real de mensajes
- [x] No simular conexión productiva
- [x] Distinguir prueba vs real (is_sandbox, test_mode flags)
- [ ] Webhook receiver WhatsApp
- [ ] Verificación firma Meta
- [ ] Envío templates interactivos
- [ ] Frontend Inbox/Kanban
- [ ] Tests automatizados

## 8. Limitaciones conocidas

1. **WhatsApp no operativo**: Solo modelos y endpoints; adapter requiere credenciales Meta Business y verificación de sandbox
2. **No hay enrutamiento automático de conversaciones**: Asignación manual o via workflow futuro
3. **SLA/Response time no calculado automáticamente**: `avg_response_time_seconds` campo existe pero sin job de cálculo
4. **Satisfacción no implementada**: `satisfaction_score` campo existe sin encuesta automática
5. **RAG para chatbot no operativo**: `enable_rag=True` pero `delegation.py` no conecta a colección vectorial
6. **Frontend pendiente**: Páginas enrutadas sin UI completa

---

**Clasificación:** IMPLEMENTADA_NO_VERIFICADA