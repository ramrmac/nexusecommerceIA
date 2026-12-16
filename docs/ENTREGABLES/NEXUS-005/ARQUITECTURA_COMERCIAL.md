# Arquitectura Comercial — NEXUS-005

**Fecha:** 2026-12-15  
**Versión:** 1.0

## 1. Visión general

Nexus Affiliate Commerce AI implementa un **motor comercial dual** que separa estrictamente dos circuitos:

```
┌─────────────────────────────────────────────────────────────────┐
│                    NEXUS COMMERCIAL ENGINE                      │
├──────────────────────────────┬──────────────────────────────────┤
│      CIRCUITO 1: AFILIADOS   │      CIRCUITO 2: COMERCIO DIRECTO │
├──────────────────────────────┼──────────────────────────────────┤
│ Nexus investiga, recomienda, │ Nexus gestiona pedidos y          │
│ crea ofertas y dirige        │ prepara integraciones de cobro    │
│ compradores a comerciantes   │ mediante Pey/CoDi (sandbox)       │
│ externos                     │                                   │
│                              │                                   │
│ La red/comerciante gestiona  │ Nexus puede cobrar directamente   │
│ el cobro                     │ (productos propios)               │
│                              │                                   │
│ Nexus registra clics y       │ Separación contable estricta:     │
│ conversiones SOLO con        │ ingresos afiliación ≠ fondos      │
│ evidencia de la red          │ cobrados por Nexus                │
└──────────────────────────────┴──────────────────────────────────┘
```

## 2. Capas de la arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                      FRONTEND (React + Vite)                    │
│  Dashboard | Market Intelligence | Product Discovery | Sales   │
│  CRM | Conversations | Agents | Workflows | Analytics          │
└──────────────────────────────┬──────────────────────────────────┘
                               │ REST API (JWT Auth)
┌──────────────────────────────▼──────────────────────────────────┐
│                      API GATEWAY (FastAPI)                      │
│  /auth | /market | /offers | /sales | /conversations           │
│  /analytics | /agents | /workflows | /approvals | /webhooks    │
│  /payments | /users | /workspaces | /ollama                    │
└──────────────────────────────┬──────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        ▼                      ▼                      ▼
┌───────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  SERVICIOS    │    │  AGENTES IA     │    │  WORKFLOWS      │
│  (Core)       │    │  (Delegación)   │    │  (Automatización)│
├───────────────┤    ├─────────────────┤    ├─────────────────┤
│ market_service│    │ Research Agent  │    │ approval_svc    │
│ product_svc   │    │ Product Analysis│    │ workflow_svc    │
│ offer_svc     │    │ Analytics Agent │    │ agent_svc       │
│ approval_svc  │    │ (Ollama local)  │    │                 │
│ delegation_svc│    │                 │    │                 │
└───────┬───────┘    └────────┬────────┘    └────────┬────────┘
        │                     │                      │
        └─────────────────────┼──────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER (SQLAlchemy + SQLite)           │
│  Workspaces → Users → MarketResearch → MarketOpportunity       │
│  AffiliateNetwork → Product → ProductEvaluation                │
│  Offer → Conversion → Campaign → LandingPage                   │
│  Lead → Contact → Conversation → Message                       │
│  Agent → Workflow → WorkflowExecution → Approval               │
│  AuditLog → Payment → Reconciliation                           │
└─────────────────────────────────────────────────────────────────┘
```

## 3. Modelo de datos comercial (entidades clave)

### 3.1 Inteligencia de Mercado (Fase A)
```python
MarketResearch          # Investigación con source_type: verified/automatic/user/estimate/hypothesis
MarketOpportunity       # Nicho evaluado: demand_score, competition_level, opportunity_score
```

### 3.2 Product Discovery (Fase B)
```python
AffiliateNetwork        # Red: awin, amazon, cj, etc. (is_sandbox=True por defecto)
Product                 # Producto afiliado: commission_rate, commission_type, status
ProductEvaluation       # Evaluación AI/humana: overall_score, recommendation (promote/test/avoid)
```

### 3.3 Motor de Ofertas (Fase C)
```python
Offer                   # Tipo: AFFILIATE | DIRECT
                        # commission_rate, commission_type, clicks_count, conversions_count
Conversion              # Estado: PENDING | VERIFIED | REJECTED | EXPIRED
                        # verification_source, verification_evidence, commission_verified
```

### 3.4 Campañas y Landing Pages (Fase D)
```python
Campaign                # Canal: EMAIL, WHATSAPP, AFFILIATE, DIRECT, etc.
LandingPage             # HTML/JSON content, A/B testing, métricas de conversión
```

### 3.5 Leads y Conversaciones (Fase E)
```python
Lead                    # Source tracking (UTM), consentimiento, pipeline_stage, score
Contact                 # Perfil extendido, company info, lifecycle_stage
Conversation            # Canal: WEB_CHAT, WHATSAPP, EMAIL; bot/human handoff
Message                 # Dirección: INBOUND/OUTBOUND; tipo: TEXT, INTERACTIVE, etc.
Chatbot                 # Configuración: system_prompt, handoff_rules, RAG
```

### 3.6 Analítica (Fase F)
```python
# Métricas separadas por circuito:
Affiliate: clicks, conversions_verified, commissions_verified
Direct: orders, revenue, payments_confirmed
Agents: task_executions, delegation_latency, success_rate
Workflows: executions, retries, approval_latency
```

## 4. Flujo comercial end-to-end

```
1. INVESTIGACIÓN (Research Agent)
   ├─ Registrar nicho → MarketResearch (source_type tracking)
   ├─ Analizar tendencias → MarketOpportunity (demand_score, competition)
   └─ Identificar oportunidades → Guardar en BD

2. DESCUBRIMIENTO (Product Analysis Agent)
   ├─ Registrar redes afiliadas → AffiliateNetwork (sandbox)
   ├─ Importar/crear productos → Product (commission_rate, status)
   ├─ Evaluar productos → ProductEvaluation (AI score, recommendation)
   └─ Comparar oportunidades → Filtrar por comisión, categoría, red

3. CREACIÓN DE OFERTA
   ├─ Seleccionar producto(s) → Offer (AFFILIATE | DIRECT)
   ├─ Definir comisión, restricciones, fechas
   ├─ Asociar a campaña opcional
   └─ Estado: DRAFT → ACTIVE (tras aprobación humana)

4. CAMPAÑA Y LANDING PAGE
   ├─ Crear campaña → Campaign (canal, presupuesto, audiencia)
   ├─ Diseñar landing page → LandingPage (builder JSON, responsive)
   ├─ Configurar formularios → Captura leads con consentimiento
   └─ Tracking UTM automático

5. EJECUCIÓN Y SEGUIMIENTO
   ├─ Registrar clics → Offer.clicks_count++ (NO son ventas)
   ├─ Capturar leads → Lead (source, UTM, consentimiento)
   ├─ Conversaciones → Conversation/Message (bot + handoff humano)
   ├─ Conversiones → Conversion (PENDING → VERIFIED con evidencia)
   └─ Verificación → Solo comisiones VERIFIED cuentan como ingresos

6. APROBACIÓN HUMANA (Puntos de control obligatorios)
   ├─ Activar oferta (DRAFT → ACTIVE)
   ├─ Publicar landing page
   ├─ Enviar campaña masiva
   ├─ Verificar conversión (PENDING → VERIFIED)
   ├─ Cambiar estado lead a CONVERTED
   └─ Workflow actions sensibles

7. ANALÍTICA Y REPORTES
   ├─ Dashboard: KPIs separados por circuito
   ├─ Market Intelligence: nichos, oportunidades, tendencias
   ├─ Product Discovery: productos, evaluaciones, comisiones
   ├─ Sales Pipeline: leads, oportunidades, forecast
   ├─ Conversions: verificadas vs pendientes, por red/oferta
   ├─ Agents: tareas, delegaciones, latencia
   └─ Workflows: ejecuciones, aprobaciones, cuellos de botella
```

## 5. Separación estricta de circuitos (Regla de oro)

```python
# En código: OfferType enum
class OfferType(str, Enum):
    AFFILIATE = "affiliate"   # Circuito 1: Nexus → comerciante externo
    DIRECT = "direct"         # Circuito 2: Nexus → cobro propio (Pey/CoDi)

# En métricas: campos separados
Offer:
    clicks_count              # Común
    conversions_count         # Común
    revenue_generated         # Común (bruto)
    commissions_verified      # Solo afiliados (neto confirmado)

Conversion:
    commission_verified       # Boolean - solo true si red confirma
    verification_source       # "awin", "amazon", "manual", "pey_webhook"
    verification_evidence     # JSON con prueba (transaction_id, screenshot, etc.)

# En reportes: NUNCA mezclar
Reporte Afiliados: commissions_verified (confirmadas por red)
Reporte Directo: payments_confirmed (confirmados por Pey/CoDi)
Reporte Consolidado: columnas separadas, totales separados
```

## 6. Multi-organización (Workspace isolation)

- Cada usuario pertenece a un `Workspace`
- Todas las consultas filtran por `workspace_id`
- Tests verifican aislamiento: usuario A no ve datos de usuario B
- Row-level security a nivel aplicación (no BD)

## 7. Autenticación y Autorización

- JWT Bearer tokens (30 min expiración)
- Roles: ADMIN, MANAGER, AGENT, VIEWER
- Endpoints protegidos con `get_current_user` dependency
- API Keys para integraciones servidor-a-servidor (webhooks)

## 8. Integraciones externas (adapters pattern)

```
┌────────────────────────────────────────────────────────────┐
│                    ADAPTER INTERFACES                       │
├──────────────────────┬──────────────────────┬──────────────┤
│ AffiliateNetwork     │ WhatsAppBusiness     │ PeyCoDi      │
│ Adapter              │ Adapter              │ Adapter      │
├──────────────────────┼──────────────────────┼──────────────┤
│ + sync_products()    │ + send_message()     │ + create_payment()
│ + get_commissions()  │ + receive_webhook()  │ + verify_payment()
│ + generate_deeplink()│ + verify_signature() │ + handle_webhook()
└──────────────────────┴──────────────────────┴──────────────┘
```

**Estado actual:** Solo interfaces definidas. Implementaciones requieren credenciales de sandbox y verificación oficial. NO hay adaptadores productivos.

## 9. Delegación IA (Ollama local)

| Modelo | Rol | Casos de uso |
|--------|-----|--------------|
| Nemotron 3 Ultra (PI) | Coordinador principal | Arquitectura, razonamiento, supervisión |
| Qwen 3.5 4B | Clasificador/Extractor | Clasificación, extracción, resúmenes |
| Qwen 3.5 9B | Analista especializado | Análisis de mercado, productos, métricas |
| Qwen 2.5 Coder | Programador | Tareas de código delimitadas |

**Regla:** Nemotron NUNCA sustituido por Qwen como coordinador. La app Nexus funciona independientemente de PI.

## 10. Puntos de extensión futuros

1. **Nuevas redes afiliadas** → Implementar `AffiliateNetworkAdapter`
2. **Nuevos canales de conversación** → Implementar `ConversationChannelAdapter`
3. **Nuevos proveedores de pago** → Implementar `PaymentProviderAdapter`
4. **Nuevos tipos de agentes** → Registrar en `AgentCapability` + `AgentService`
5. **Nuevos pasos de workflow** → Definir en `WorkflowDefinition` + `WorkflowService`

---

**Nota:** Esta arquitectura refleja el código REAL implementado al cierre de NEXUS-005. No incluye funcionalidades planificadas sin código.