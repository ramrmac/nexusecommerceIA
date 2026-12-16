# Agentes y Workflows — NEXUS-005 Fase H

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_NO_VERIFICADA (modelos y endpoints listos, motor de ejecución no operativo)

## 1. Resumen

El módulo **Agentes y Workflows** integra los módulos comerciales con los agentes IA existentes (Research, Product Analysis, Analytics) y define workflows que conectan investigación → descubrimiento → evaluación → propuesta → aprobación → campaña → seguimiento.

## 2. Agentes existentes (app/models/agent.py)

### Agent (Modelo base)
```python
class Agent(BaseModel):
    name: str
    slug: str (unique)
    description: str | None
    agent_type: AgentType               # RESEARCH | PRODUCT_ANALYSIS | ANALYTICS | COORDINATOR | CUSTOM
    status: AgentStatus                 # ACTIVE | INACTIVE | TRAINING | ERROR | MAINTENANCE
    
    # Configuración IA
    system_prompt: str
    model: str = "qwen3.5:9b"
    temperature: float = 0.7
    max_tokens: int = 4096
    
    # Capacidades (FK a AgentCapability)
    capabilities: list[AgentCapability]
    
    # Delegación
    delegation_enabled: bool = True
    ollama_model: str | None            # Override modelo específico
    
    # Métricas
    total_tasks: int = 0
    successful_tasks: int = 0
    failed_tasks: int = 0
    avg_latency_ms: float = 0.0
    
    workspace_id: UUID
```

### AgentType (Enum)
| Valor | Rol | Modelo recomendado |
|-------|-----|-------------------|
| `research` | Investigación nichos/mercado | Qwen 3.5 9B |
| `product_analysis` | Evaluación productos | Qwen 3.5 9B |
| `analytics` | Análisis resultados/métricas | Qwen 3.5 4B |
| `coordinator` | Orquestación (solo Nemotron/PI) | Nemotron 3 Ultra |
| `custom` | Propósito específico | Según caso |

### AgentCapability (Modelo)
```python
class AgentCapability(BaseModel):
    name: str                           # "market_research", "product_evaluation", "data_analysis"
    description: str
    input_schema: dict                  # JSON Schema de entrada
    output_schema: dict                 # JSON Schema de salida
    requires_approval: bool = False     # Si la acción resultante requiere aprobación humana
    risk_level: RiskLevel               # LOW | MEDIUM | HIGH | CRITICAL
```

### AgentTask (Modelo)
```python
class AgentTask(BaseModel):
    agent_id: UUID
    capability_name: str
    input_data: dict                    # Parámetros según input_schema
    output_data: dict | None            # Resultado según output_schema
    status: TaskStatus                  # PENDING | RUNNING | COMPLETED | FAILED | CANCELLED
    error_message: str | None
    latency_ms: int | None
    started_at: datetime
    completed_at: datetime | None
    workspace_id: UUID
    triggered_by: TaskTrigger           # MANUAL | SCHEDULED | WORKFLOW | WEBHOOK | API
    workflow_execution_id: UUID | None  # Si parte de workflow
```

## 3. Workflows (app/models/workflow.py)

### WorkflowDefinition
```python
class WorkflowDefinition(BaseModel):
    name: str
    slug: str (unique)
    description: str | None
    version: int = 1
    status: WorkflowStatus              # DRAFT | ACTIVE | DEPRECATED | ARCHIVED
    
    # Definición (JSON con nodos y edges)
    definition: dict                    # {nodes: [...], edges: [...]}
    
    # Configuración
    timeout_seconds: int = 3600
    max_retries: int = 3
    retry_delay_seconds: int = 60
    
    workspace_id: UUID
```

### WorkflowExecution
```python
class WorkflowExecution(BaseModel):
    workflow_id: UUID
    status: ExecutionStatus             # PENDING | RUNNING | COMPLETED | FAILED | CANCELLED | PAUSED
    input_data: dict
    output_data: dict | None
    current_node: str | None
    error_message: str | None
    started_at: datetime
    completed_at: datetime | None
    retry_count: int = 0
    workspace_id: UUID
    triggered_by: ExecutionTrigger      # MANUAL | SCHEDULED | WEBHOOK | API | AGENT
```

### Nodos de workflow soportados
| Tipo | Descripción | Parámetros |
|------|-------------|------------|
| `agent_task` | Ejecutar capacidad de agente | agent_id, capability, input_mapping |
| `human_approval` | Pausar para aprobación | approvers, timeout, escalation |
| `condition` | Ramificación condicional | expression (Jinja2/JSONLogic) |
| `transform` | Transformar datos | template (Jinja2) |
| `webhook` | Llamar HTTP externo | url, method, headers, body_template |
| `delay` | Espera temporal | seconds |
| `subworkflow` | Ejecutar sub-workflow | workflow_id, input_mapping |

## 4. Endpoints API

### Agentes (app/api/v1/endpoints/agents.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/agents` | Listar agentes |
| POST | `/api/v1/agents` | Crear agente |
| GET | `/api/v1/agents/{id}` | Obtener agente |
| PATCH | `/api/v1/agents/{id}` | Actualizar agente |
| POST | `/api/v1/agents/{id}/execute` | Ejecutar capacidad (delegación) |
| GET | `/api/v1/agents/{id}/tasks` | Historial de tareas |
| GET | `/api/v1/agents/capabilities` | Listar capacidades disponibles |

### Workflows (app/api/v1/endpoints/workflows.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/workflows` | Listar definiciones |
| POST | `/api/v1/workflows` | Crear definición |
| GET | `/api/v1/workflows/{id}` | Obtener definición |
| PATCH | `/api/v1/workflows/{id}` | Actualizar definición |
| POST | `/api/v1/workflows/{id}/execute` | Ejecutar workflow |
| GET | `/api/v1/workflows/{id}/executions` | Listar ejecuciones |
| GET | `/api/v1/workflows/executions/{exec_id}` | Obtener ejecución |
| POST | `/api/v1/workflows/executions/{exec_id}/retry` | Reintentar fallida |
| POST | `/api/v1/workflows/executions/{exec_id}/cancel` | Cancelar en curso |

### Aprobaciones (app/api/v1/endpoints/approvals.py)
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/approvals` | Listar pendientes (filtros: status, type, assignee) |
| POST | `/api/v1/approvals` | Crear solicitud |
| GET | `/api/v1/approvals/{id}` | Obtener solicitud |
| POST | `/api/v1/approvals/{id}/approve` | Aprobar (con comentario) |
| POST | `/api/v1/approvals/{id}/reject` | Rechazar (con razón) |
| POST | `/api/v1/approvals/{id}/delegate` | Delegar a otro aprobador |

## 5. Workflow comercial estándar (7 pasos)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    WORKFLOW COMERCIAL ESTÁNDAR                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  1. INVESTIGACIÓN DE NICHO                                                  │
│     ├─ Agent: Research Agent                                                │
│     ├─ Capability: market_research                                          │
│     ├─ Input: {niche_category, objective, source_types}                    │
│     ├─ Output: MarketResearch (findings, confidence, demand_score)         │
│     └─ Acción: Crear MarketOpportunity si opportunity_score > 70           │
│                                                                             │
│  2. DESCUBRIMIENTO DE PRODUCTOS                                             │
│     ├─ Agent: Product Analysis Agent                                        │
│     ├─ Capability: product_discovery                                        │
│     ├─ Input: {market_opportunity_id, networks, filters}                   │
│     ├─ Output: Lista Product + ProductEvaluation (recommendation)          │
│     └─ Acción: Filtrar promote/test, crear ofertas candidatas              │
│                                                                             │
│  3. EVALUACIÓN DE OPORTUNIDADES                                             │
│     ├─ Agent: Product Analysis Agent                                        │
│     ├─ Capability: opportunity_scoring                                      │
│     ├─ Input: {product_ids, criteria_weights}                              │
│     ├─ Output: Ranking con scores (demanda, competencia, comisión, riesgo) │
│     └─ Acción: Seleccionar top 3 para propuesta                            │
│                                                                             │
│  4. PROPUESTA DE OFERTA                                                     │
│     ├─ Agent: Coordinator (humano)                                          │
│     ├─ Tipo: Human Approval Node                                            │
│     ├─ Input: {selected_products, commission_rates, campaign_brief}        │
│     ├─ Output: Offer(s) creadas en DRAFT                                    │
│     └─ Acción: Requiere APROBACIÓN HUMANA (Manager/Admin)                  │
│                                                                             │
│ 5. APROBACIÓN HUMANA                                                        │
│     ├─ Notification: Email/In-app a aprobadores                            │
│     ├─ Timeout: 48h → escalation a Admin                                    │
│     ├─ Decisión: APPROVE → status=ACTIVE | REJECT → status=ARCHIVED        │
│     └─ Audit: approval_id, approver_id, timestamp, comments               │
│                                                                             │
│ 6. CREACIÓN DE CAMPAÑA                                                      │
│     ├─ Agent: Analytics Agent (opcional)                                    │
│     ├─ Capability: campaign_optimization                                    │
│     ├─ Input: {offer_id, target_audience, budget, channels}                │
│     ├─ Output: Campaign + LandingPage creadas en DRAFT                     │
│     └─ Acción: Requiere APROBACIÓN HUMANA para publicar                    │
│                                                                             │
│ 7. SEGUIMIENTO DE RESULTADOS                                                │
│     ├─ Agent: Analytics Agent                                               │
│     ├─ Capability: performance_monitoring                                   │
│     ├─ Schedule: Diario (cron)                                              │
│     ├─ Input: {campaign_id, offer_ids, date_range}                         │
│     ├─ Output: MetricSnapshot + Alertas (conversión < threshold)           │
│     └─ Acción: Notificar si metrics.deviation > 20%                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 6. Responsabilidades de agentes

| Agente | Responsabilidades | Capacidades clave |
|--------|-------------------|-------------------|
| **Research Agent** | Investigación nichos, tendencias, competencia, demanda | `market_research`, `trend_analysis`, `competitor_intel`, `opportunity_scoring` |
| **Product Analysis Agent** | Evaluación productos, scoring, recomendaciones | `product_discovery`, `product_evaluation`, `commission_analysis`, `opportunity_scoring` |
| **Analytics Agent** | Análisis resultados, métricas, alertas, optimización | `performance_monitoring`, `campaign_optimization`, `revenue_attribution`, `forecasting` |

**No crear agentes duplicados sin justificación.** Usar capacidades existentes.

## 7. Delegación a Ollama (app/services/delegation.py)

```python
class DelegationService:
    async def delegate_task(
        self,
        agent: Agent,
        capability: AgentCapability,
        input_data: dict,
        workspace_id: UUID
    ) -> AgentTask:
        # 1. Validar input contra capability.input_schema
        # 2. Construir prompt con system_prompt + few-shots
        # 3. Llamar Ollama (httpx POST /api/generate)
        # 4. Validar output contra capability.output_schema
        # 5. Guardar AgentTask con input/output/latency
        # 6. Retornar task completado
```

**Modelos por tipo de tarea:**
- Clasificación/Extracción/Resúmenes → Qwen 3.5 4B
- Análisis especializados → Qwen 3.5 9B
- Tareas código → Qwen 2.5 Coder
- Coordinación → Nemotron 3 Ultra (PI, no Ollama)

**Estado actual:** Servicio definido pero **NO operativo** (Ollama client no implementado, health check TODO).

## 8. Aprobaciones humanas (Puntos de control obligatorios)

| Acción | Requiere aprobación | Quién aprueba | Timeout |
|--------|---------------------|---------------|---------|
| Activar oferta (DRAFT→ACTIVE) | ✅ SÍ | Manager/Admin | 48h |
| Publicar landing page | ✅ SÍ | Manager/Admin | 24h |
| Enviar campaña masiva | ✅ SÍ | Manager/Admin | 24h |
| Verificar conversión | ✅ SÍ | Manager/Admin | 72h |
| Cambiar lead a CONVERTED | ✅ SÍ | Owner/Manager | 24h |
| Ejecutar webhook externo sensible | ✅ SÍ | Admin | 1h |
| Cambiar config de chatbot | ⚠️ OPCIONAL | Owner | - |

**Registro en auditoría:** Cada aprobación crea `Approval` record con `approver_id`, `decision`, `comments`, `timestamp`.

## 9. Tests

- `backend/tests/test_agents.py` — CRUD agentes, capacidades
- `backend/tests/test_agents_workflows_validation.py` — Validación esquemas
- `backend/tests/test_agents_workflows_http.py` — HTTP endpoints
- `backend/tests/test_workflows.py` — CRUD workflows, ejecuciones
- `backend/tests/test_approvals.py` — Flujo aprobación/rechazo

**Resultado:** Tests PASSED pero **motor de ejecución no verificado** (workflows no se ejecutan automáticamente).

## 10. Frontend (Pendiente)

**Páginas enrutadas:**
- `/agents` — Lista, detalle, ejecución manual de capacidades
- `/workflows` — Editor visual (nodos/edges), lista ejecuciones
- `/approvals` — Centro de aprobaciones (pendientes, historial)
- `/workflow-automation` — Dashboard automatización

**Componentes necesarios:**
- Workflow builder (React Flow / custom DnD)
- Agent capability executor panel
- Approval inbox (kanban: pending/approved/rejected)
- Execution timeline view

## 11. Checklist de aceptación Fase H

- [x] Modelos: Agent, AgentCapability, AgentTask, WorkflowDefinition, WorkflowExecution, Approval
- [x] Endpoints CRUD agentes, capacidades, tareas
- [x] Endpoints CRUD workflows, ejecuciones, retry/cancel
- [x] Endpoints aprobaciones (crear, aprobar, rechazar, delegar)
- [x] Definir responsabilidades: Research, Product Analysis, Analytics
- [x] No agentes duplicados sin justificación
- [x] Workflow 7 pasos definido (investigación → descubrimiento → evaluación → propuesta → aprobación → campaña → seguimiento)
- [x] Agentes proponen, acciones sensibles requieren aprobación humana
- [x] Registrar cada ejecución y resultado (AgentTask, WorkflowExecution)
- [x] Delegación Ollama preparada (servicio definido, modelos asignados)
- [ ] Motor de ejecución workflows operativo (scheduler, retry, recovery)
- [ ] Delegación Ollama funcional (httpx client, validación schemas)
- [ ] Centro de aprobaciones frontend
- [ ] Tests de integración end-to-end

## 12. Limitaciones conocidas

1. **Motor de workflows no ejecuta**: Definiciones se crean pero no hay scheduler/worker que procese `WorkflowExecution` PENDING→RUNNING
2. **Delegación Ollama no funcional**: `delegation.py` tiene TODO en health check; no hay httpx client real
3. **Agentes no registrados en BD**: Tablas vacías; no hay seed data de agentes por defecto
4. **Aprobaciones sin notificaciones**: Email/In-app/Slack no implementado
5. **Frontend pendiente**: Editor workflow, approval inbox, agent panel sin UI
6. **Retry/Recovery no implementado**: `max_retries` en modelo pero sin logic

---

**Clasificación:** IMPLEMENTADA_NO_VERIFICADA