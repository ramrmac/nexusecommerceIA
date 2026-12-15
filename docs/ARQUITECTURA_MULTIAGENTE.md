# ARQUITECTURA MULTIAGENTE - ESTADO Y PLAN

**Fecha:** 2024-12-14  
**Versión:** 1.0  
**Basado en:** Especificación NEXUS-000 sección 8

---

## 1. ESTADO ACTUAL DE LA ARQUITECTURA MULTIAGENTE

### 1.1 Existencia Real vs Propuesta

| Componente | Estado Real | Evidencia |
|------------|-------------|-----------|
| **Instancia Principal (Nemotron 3 Ultra)** | 🔴 **NO VERIFICADO** | Declarada en specs, no hay código de orquestación |
| **Instancia Hija (Ollama + Qwen)** | 🔴 **NO VERIFICADO** | No hay bridge PI ↔ Ollama, no hay modelos confirmados |
| **CVA v1.2 + Obsidian** | 🔴 **NO DETECTADO** | Sin configuración, sin vault, sin bridge en proyecto |
| **Agentes de IA (Market, Affiliate, Product, Sales, Chat, Payment, Analytics)** | 🟡 **SOLO TIPOS** | Definidos en `src/types/index.ts` como interfaces, sin implementación |
| **Orquestador** | 🟡 **SOLO TIPOS** | Tipo `AgentCollaborationEdge` + endpoint `api.agents.getCollaborationGraph` |
| **Protocolo de delegación** | 🟡 **SOLO ESPECIFICACIÓN** | Documentado en NEXUS-000, no implementado |
| **Política de delegación (4B/9B/Coder)** | 🟡 **SOLO ESPECIFICACIÓN** | Documentado en NEXUS-000 |

### 1.2 Tipos Definidos (En `src/types/index.ts`)

```typescript
// Agente base
interface Agent {
  id: string;
  name: string;
  type: AgentType;
  status: AgentStatus;
  capabilities: AgentCapability[];
  config: Record<string, unknown>;
  metrics: AgentMetrics;
  createdAt: ISODateString;
  updatedAt: ISODateString;
  isDemo: boolean;
}

type AgentType = 
  | 'orchestrator' 
  | 'market' 
  | 'affiliate' 
  | 'product' 
  | 'sales' 
  | 'chat' 
  | 'payment' 
  | 'analytics';

type AgentStatus = 'active' | 'paused' | 'error' | 'maintenance' | 'initializing';

// Capacidad tipada
interface AgentCapability {
  name: string;
  description: string;
  inputSchema: Record<string, unknown>;  // JSON Schema
  outputSchema: Record<string, unknown>; // JSON Schema
  requiresHumanApproval: boolean;
  estimatedDurationMs: number;
}

// Colaboración entre agentes
interface AgentCollaborationEdge {
  id: string;
  fromAgentId: string;
  toAgentId: string;
  type: 'sequential' | 'parallel' | 'conditional' | 'feedback';
  config: Record<string, unknown>;
  isActive: boolean;
}

// Métricas
interface AgentMetrics {
  totalExecutions: number;
  successRate: number;
  averageDurationMs: number;
  lastExecutionAt: ISODateString;
  errorRate: number;
  costEstimate: Money;
}
```

**Estado:** Tipado exhaustivo listo para implementación. **Cero runtime.**

---

## 2. VERIFICACIÓN DE RECURSOS LOCALES (Pendiente)

> **ACCIÓN REQUERIDA**: Ejecutar comandos de verificación en máquina local

### 2.1 Hardware Disponible (Declarado en NEXUS-000)
- GPU: NVIDIA RTX 3050 8 GB VRAM
- CPU: Intel i5-12400F (6 cores, 12 threads)
- RAM: 32 GB DDR4
- Almacenamiento: SSD + HDD

### 2.2 Verificación Ollama + Modelos (PENDIENTE)

```bash
# Comandos a ejecutar:
ollama list                    # Modelos instalados
ollama ps                      # Modelos cargados en VRAM
nvidia-smi                     # VRAM libre/usada
free -h                        # RAM disponible
```

**Modelos esperados:**
| Modelo | Tamaño | VRAM estimada (4-bit) | Uso previsto |
|--------|--------|----------------------|--------------|
| qwen3.5:4b | ~2.5 GB | ~3 GB | Delegación ligera |
| qwen3.5:9b | ~5.5 GB | ~6 GB | Delegación especializada |
| qwen2.5-coder:7b | ~4 GB | ~5 GB | Tareas código |

**Restricción CRÍTICA:** RTX 3050 8 GB → **Solo 1 modelo 9B O 2 modelos 4B simultáneos**. Gestión de carga/descarga obligatoria.

### 2.3 Verificación CVA + Obsidian (PENDIENTE)

```bash
# Verificar:
ls -la ~/.obsidian/                    # Vault existe?
ls -la ~/nexus-vault/                  # Vault proyecto?
which cva                              # CLI disponible?
cva --version                          # Versión
cva doctor                             # Health check (si existe)
```

**Preguntas por resolver:**
- ¿CVA está instalado como extensión PI?
- ¿Hay bridge TypeScript/Python funcional?
- ¿Permisos de lectura/escritura en vault?
- ¿Comandos reales: `cva read`, `cva write`, `cva search`?

---

## 3. ARQUITECTURA OBJETIVO (Post-MVP)

### 3.1 Diagrama de Alto Nivel

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PI + NEMOTRON 3 ULTRA (Principal)                │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │  ORQUESTADOR CENTRAL                                        │   │
│  │  - Planificación estratégica                                │   │
│  │  - Descomposición de tareas                                 │   │
│  │  - Coordinación agentes                                     │   │
│  │  - Validación resultados                                    │   │
│  │  - Decisiones críticas (finanzas, seguridad, arquitectura)  │   │
│  │  - Persistencia en CVA (decisiones, hallazgos, riesgos)     │   │
│  └──────────────────────────┬──────────────────────────────────┘   │
│                             │                                        │
│         ┌───────────────────┼───────────────────┐                   │
│         ▼                   ▼                   ▼                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐             │
│  │ DELEGACIÓN  │    │ DELEGACIÓN  │    │ DELEGACIÓN  │             │
│  │ LIGERA      │    │ ESPECIALIZ. │    │ CODING      │             │
│  │ (Qwen 4B)   │    │ (Qwen 9B)   │    │ (Coder 7B)  │             │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘             │
│         │                  │                  │                    │
│         ▼                  ▼                  ▼                    │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐             │
│  │ - Metadata  │    │ - Code      │    │ - Refactor  │             │
│  │   extraction│    │   review    │    │   implementations    │
│  │ - Classification          │    │ - Bug       │    │ - Tests     │
│  │ - Summarization           │    │   detection │    │ - Boilerplate    │
│  │ - Log analysis            │    │ - API       │    │ - Migrations    │
│  │ - Pattern detection       │    │   contracts │    │                 │
│  │ - Inventory prep          │    │ - Research  │    │                 │
│  └─────────────┘    └─────────────┘    └─────────────┘             │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CVA v1.2 + OBSIDIAN VAULT                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌──────────┐  │
│  │ Decisiones  │  │ Requisitos  │  │ Hallazgos   │  │ Riesgos  │  │
│  │ Arquitect.  │  │ Confirmados │  │ Técnicos    │  │ Bloqueos │  │
│  └─────────────┘  └─────────────┘  └─────────────┘  └──────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 Agentes de Dominio (Runtime Futuro)

| Agente | Tipo | Responsabilidad Principal | Capacidades Clave | Aprobación Humana |
|--------|------|---------------------------|-------------------|-------------------|
| **Orchestrator** | orchestrator | Planificación, coordinación, validación | Task decomposition, agent routing, result synthesis | Sí (decisiones críticas) |
| **Market Agent** | market | Investigación nichos, tendencias, competencia | Web scraping, API trends, scoring, reporting | No (solo insights) |
| **Affiliate Agent** | affiliate | Sync redes, catálogo, comisiones, restricciones | API Awin/Amazon/CJ, data normalization, alerting | Sí (alta redes) |
| **Product Agent** | product | Evaluación, scoring, comparación, selección | Profitability calc, quality check, recommendation | Sí (selección final) |
| **Sales Agent** | sales | Landing pages, funnels, campañas, leads | Copy generation, design, optimization, tracking | Sí (lanzar campañas) |
| **Chat Agent** | chat | Atención cliente, recomendación, captura leads | RAG catálogo, intent classification, escalation | Sí (escalamiento) |
| **Payment Agent** | payment | Pey/CoDi cobros, webhooks, conciliación, reporting | QR generation, webhook processing, reconciliation | **SÍ (todo financiero)** |
| **Analytics Agent** | analytics | Dashboards, atribución, alertas, reportes | SQL generation, visualization, anomaly detection | No (read-only) |

---

## 4. PROTOCOLO DE DELEGACIÓN (Especificación NEXUS-000)

### 4.1 Formato de Tarea Delegada (JSON)

```json
{
  "delegationId": "del_20241214_001",
  "timestamp": "2024-12-14T10:30:00Z",
  "model": "qwen3.5:9b",
  "reason": "Análisis de dependencias package.json + seguridad",
  "task": {
    "objective": "Identificar vulnerabilidades en dependencias y proponer actualizaciones seguras",
    "context": {
      "project": "nexuscommerceia",
      "phase": "NEXUS-000 audit",
      "files": ["package.json", "package-lock.json"]
    },
    "referenceFiles": [
      "docs/INVENTARIO_TECNICO.md",
      "package.json"
    ],
    "instructions": [
      "Ejecutar npm audit",
      "Clasificar por severidad",
      "Proponer fixes compatibles con React 19 + TS 7",
      "Identificar dependencias abandonadas"
    ],
    "constraints": [
      "No ejecutar npm install",
      "No modificar package.json",
      "Solo análisis, no implementación"
    ],
    "expectedFormat": {
      "type": "markdown",
      "sections": ["Resumen", "Vulnerabilidades Críticas", "Recomendaciones", "Riesgos"]
    },
    "acceptanceCriteria": [
      "Lista completa vulnerabilidades con CVE",
      "Fix propuesto por cada una",
      "Impacto en build verificado"
    ]
  }
}
```

### 4.2 Formato de Respuesta Esperado

```json
{
  "delegationId": "del_20241214_001",
  "status": "completed",
  "model": "qwen3.5:9b",
  "durationMs": 45000,
  "result": {
    "summary": "Encontradas 3 vulnerabilidades moderadas...",
    "findings": [...],
    "recommendations": [...],
    "risks": [...]
  },
  "validation": {
    "nemotronReview": "pending",
    "accepted": false,
    "notes": ""
  }
}
```

### 4.3 Registro de Delegaciones (Log en CVA)

```markdown
# Delegation Log

## del_20241214_001 - 2024-12-14T10:30:00Z
- **Modelo**: qwen3.5:9b
- **Motivo**: Análisis dependencias seguridad
- **Tarea**: npm audit + clasificación + fixes
- **Archivos**: package.json, package-lock.json
- **Resultado**: 3 moderadas, 0 críticas. Fixes propuestos.
- **Duración**: 45s
- **Validación Nemotron**: ✅ Aceptado
- **Estado**: COMPLETADO
```

---

## 5. GESTIÓN DE RECURSOS (RTX 3050 8GB)

### 5.1 Estrategia de Carga de Modelos

| Escenario | Modelos Cargados | VRAM Estimada | Acción |
|-----------|------------------|---------------|--------|
| **Idle** | Ninguno | 0 GB | Descargar todos |
| **Delegación Ligera** | qwen3.5:4b | ~3 GB | Cargar 4B, descargar otros |
| **Delegación Especializada** | qwen3.5:9b | ~6 GB | Descargar 4B, cargar 9B |
| **Coding Task** | qwen2.5-coder:7b | ~5 GB | Descargar otros, cargar Coder |
| **Paralelo (máx)** | qwen3.5:4b + qwen2.5-coder:7b | ~8 GB | Límite duro, sin 9B |

### 5.2 Políticas de Gestión

```python
# Pseudocódigo gestor de modelos
class ModelManager:
    VRAM_LIMIT_GB = 7.5  # Reservar 0.5GB sistema
    
    def load_model(self, model_name: str):
        required = self.get_vram_estimate(model_name)
        current = self.get_loaded_vram()
        
        if current + required > self.VRAM_LIMIT_GB:
            self.unload_least_recently_used(required)
        
        return ollama.load(model_name)
    
    def unload_least_recently_used(self, needed_gb: float):
        # Descargar modelos no usados recientemente hasta liberar needed_gb
        pass
    
    def execute_with_model(self, model: str, task: DelegationTask):
        self.load_model(model)
        try:
            return ollama.generate(model, task.prompt)
        finally:
            # Opcional: mantener cargado si próxima tarea usa mismo
            pass
```

### 5.3 Límites y Timeouts

| Parámetro | Valor | Justificación |
|-----------|-------|---------------|
| **Max tokens respuesta** | 4096 | Evitar OOM en contexto largo |
| **Timeout delegación** | 120 seg | Qwen 9B puede ser lento en 8GB |
| **Reintentos** | 2 | Transitorios de Ollama |
| **Concurrencia max** | 1 delegación activa | VRAM límite |
| **Fallback si Ollama down** | Nemotron directo / error controlado | No bloquear pipeline |

---

## 6. PERSISTENCIA CVA - POLÍTICA

### 6.1 Qué Guardar (Nemotron decide)

| Categoría | Ejemplos | Frecuencia |
|-----------|----------|------------|
| **Decisiones Arquitectónicas** | "Usar FastAPI + PostgreSQL", "Monorepo para hackatón" | Por decisión |
| **Requisitos Confirmados** | "Pey sandbox credentials obtained", "Hackatón date: Jan 15" | Por confirmación |
| **Cambios de Alcance** | "Eliminar WhatsApp del MVP", "Añadir HTTP 402 post-hackatón" | Por cambio |
| **Hallazgos Técnicos** | "VRAM limit: 1 model at a time", "TypeScript 7 beta breaks build" | Por hallazgo |
| **Resultados Auditoría** | Este reporte, competitivo, hackatón analysis | Por fase |
| **Resultados Tests** | "Pey webhook integration test passed", "Load test: 50 RPS" | Por test |
| **Integraciones Verificadas** | "Awin sandbox API working", "CoDi QR generation confirmed" | Por verificación |
| **Errores Importantes** | "Webhook signature validation failed", "Ollama OOM on 9B+4B" | Por error |
| **Riesgos** | "Pey credentials not obtained yet", "Team size limit unclear" | Por identificación |
| **Pendientes** | "Verify CVA permissions", "Get hackatón official rules" | Por identificación |
| **Decisiones Rechazadas** | "No usar Supabase: vendor lock-in", "No implementar POS: out of scope" | Por rechazo |

### 6.2 Qué NO Guardar

- Razonamiento interno paso a paso
- Conversaciones completas
- Código generado intermedio (solo versión final)
- Logs verbosos de herramientas
- Especulaciones no validadas

### 6.3 Formato de Persistencia (Markdown en Vault)

```
vault/
├── decisions/
│   ├── 2024-12-14_backend-fastapi-postgresql.md
│   └── 2024-12-14_monorepo-structure.md
├── requirements/
│   └── 2024-12-14_hackaton-pey-integration.md
├── findings/
│   ├── 2024-12-14_vram-limitation-rtx3050.md
│   └── 2024-12-14_typescript7-beta-risks.md
├── risks/
│   └── 2024-12-14_pey-credentials-pending.md
└── audit/
    └── 2024-12-14_NEXUS-000_full-audit.md
```

---

## 7. PLAN DE IMPLEMENTACIÓN MULTIAGENTE

### Fase 0: Verificación (ESTA SEMANA)
- [ ] Verificar Ollama + modelos instalados (`ollama list`)
- [ ] Verificar VRAM real disponible (`nvidia-smi`)
- [ ] Verificar CVA/Obsidian instalación y permisos
- [ ] Probar delegación simple: Nemotron → Qwen 4B (extracción metadata)

### Fase 1: Protocolo Básico (SEMANA 1-2)
- [ ] Implementar `DelegationManager` en backend (Python)
- [ ] Bridge PI ↔ Ollama (HTTP API local)
- [ ] Formato JSON estandarizado request/response
- [ ] Logging de delegaciones en archivos locales (pre-CVA)
- [ ] Test: Delegación ligera → Qwen 4B → resultado validado

### Fase 2: Agentes de Dominio Mínimos (SEMANA 2-3)
- [ ] **Market Agent**: Prompt template + parsing output estructurado
- [ ] **Affiliate Agent**: Prompt template + API mock integration
- [ ] **Orchestrator**: Routing simple basado en task type
- [ ] Integración con CVA (si disponible) o archivos Markdown

### Fase 3: Agentes Avanzados (POST-HACKATÓN)
- [ ] Payment Agent (crítico: supervisión humana obligatoria)
- [ ] Chat Agent con RAG sobre catálogo
- [ ] Analytics Agent con SQL generation
- [ ] Grafo colaboración multi-agente dinámico

---

## 8. RIESGOS Y MITIGACIONES

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| **Ollama no instalado / modelos no disponibles** | MEDIA | ALTO | Verificar YA. Fallback: API externas (OpenAI, Anthropic) con budget control |
| **VRAM insuficiente para modelo requerido** | ALTA | CRÍTICO | Quantization 4-bit obligatoria. Offload a CPU si necesario. Secuencial estricto. |
| **CVA no funcional / sin permisos** | MEDIA | MEDIO | Fallback: archivos Markdown locales en `/docs/memory/` + git commit |
| **Nemotron delega sin validar resultados** | BAJA | ALTO | Protocolo obliga validación. Checklist automático en DelegationManager. |
| **Delegaciones en bucle / infinitas** | BAJA | MEDIO | Max depth = 3. Circuit breaker tras 3 fallos. |
| **Latencia delegación > 2 min** | MEDIA | MEDIO | Timeout 120s. Streaming response. Cache resultados idempotentes. |

---

## 9. CONCLUSIÓN

**La arquitectura multiagente está 100% en fase de ESPECIFICACIÓN.** Existen:
- ✅ Tipos TypeScript exhaustivos para agentes, capacidades, colaboración
- ✅ Endpoints API tipados para gestión de agentes
- ✅ Especificación completa de delegación, recursos, persistencia (NEXUS-000)

**Faltan TODOS los componentes de runtime:**
- ❌ Orquestador real
- ❌ Bridge PI ↔ Ollama
- ❌ Modelos verificados y funcionando
- ❌ CVA/Obsidian operativo
- ❌ Delegaciones reales ejecutadas
- ❌ Agentes de dominio con prompts funcionales

**Recomendación:** **NO invertir en multiagente para MVP hackatón.** Enfocar 100% en backend + Pey/CoDi + frontend conectado. Multiagente = diferenciador post-hackatón.

---

**Próxima Acción:** Verificar recursos locales (Ollama, modelos, CVA) esta semana antes de cualquier compromiso de implementación.