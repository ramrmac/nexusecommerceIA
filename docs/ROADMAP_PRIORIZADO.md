# ROADMAP PRIORIZADO - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2024-12-14  
**Versión:** 1.0  
**Horizonte:** Hackatón México 2026 (asumido Enero 2026) + Post-Hackatón  
**Principio:** **Un flujo comercial funcional end-to-end > 10 módulos parciales**

---

## 1. ESTRATEGIA DE PRIORIZACIÓN

### Matriz de Decisión (RICE simplificado)

| Iniciativa | Reach (Usuarios) | Impact (Negocio) | Confidence | Effort (Semanas) | Score | Prioridad |
|------------|------------------|------------------|------------|------------------|-------|-----------|
| Backend + Pey/CoDi Sandbox | 5 | 5 | 5 | 3 | 41.7 | **P0 - BLOQUEADOR** |
| Git + CI/CD básico | 5 | 4 | 5 | 0.5 | 200 | **P0 - INMEDIATO** |
| Flujo Afiliado Demo (Producto → Landing → Redirect) | 4 | 4 | 4 | 2 | 32 | **P1 - MVP CORE** |
| Flujo Pey/CoDi Demo (QR → Pago → Webhook) | 5 | 5 | 4 | 2 | 50 | **P1 - MVP CORE** |
| Dashboard Real (datos backend) | 4 | 3 | 4 | 1 | 48 | **P1 - MVP CORE** |
| Market Agent Real (1 nicho real) | 3 | 4 | 3 | 2 | 18 | **P2 - DIFERENCIADOR** |
| Affiliate Sync Real (Awin sandbox) | 3 | 3 | 2 | 2 | 9 | **P2 - DIFERENCIADOR** |
| Multi-agente Básico (Orchestrator + 1 agente) | 2 | 4 | 2 | 3 | 5.3 | **P3 - POST-HACKATÓN** |
| WhatsApp Integration | 2 | 3 | 1 | 3 | 2 | **P4 - FUTURO** |
| Workflows Visual Builder | 2 | 3 | 2 | 4 | 3 | **P4 - FUTURO** |

---

## 2. ROADMAP DETALLADO POR FASES

### FASE 0: FUNDACIÓN - ESTA SEMANA (Bloqueadores Críticos)
*Objetivo: Tener repo, backend skeleton, y credenciales Pey en marcha*

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T001** | Git Init + GitHub | `git init`, commit inicial, repo GitHub, branch protection | PM/Dev | - | Repo público/privado con historial, issues, projects | URL GitHub | 🔴 PENDIENTE |
| **T002** | Verificar Ollama + Modelos | `ollama list`, `nvidia-smi`, test carga qwen3.5:4b/9b | IA Lead | - | Al menos qwen3.5:4b funcionando, VRAM mapeada | Logs + captura | 🔴 PENDIENTE |
| **T003** | Verificar CVA/Obsidian | `cva doctor`, `ctx_doctor`, vault check | IA Lead | - | Documentado estado real (funcional/no) | `AUDITORIA_CVA.md` actualizado | 🔴 PENDIENTE |
| **T004** | Registrar Pey Sandbox | Cuenta developer Pey, solicitar credenciales sandbox | PM/Backend | - | Credenciales obtenidas O mock server planificado | Email confirmación / mock spec | 🔴 PENDIENTE |
| **T005** | Backend Skeleton FastAPI | `poetry init`, deps, estructura carpetas, health check | Backend | T001 | `uvicorn main:app` levanta en :8000, `/health` returns 200 | Logs servidor | 🔴 PENDIENTE |
| **T006** | Vite Proxy Config | `vite.config.ts`: proxy `/api` → `http://localhost:8000` | Frontend | T005 | `npm run dev` + backend → sin CORS errors | DevTools Network | 🔴 PENDIENTE |
| **T007** | Apagar Mock Mode | `VITE_USE_MOCK_DATA=false`, conectar apiClient real | Frontend | T006 | Dashboard carga datos de backend (aunque vacíos) | Console logs | 🔴 PENDIENTE |
| **T008** | Definir MVP por Escrito | Documento `MVP_SCOPE.md` con 2 flujos exactos, fuera de scope | PM/Arch | - | Firmado por equipo, 0 ambigüedad | `MVP_SCOPE.md` | 🔴 PENDIENTE |

---

### FASE 1: MVP HACKATÓN - SEMANAS 1-2 (Core Crítico)
*Objetivo: Dos flujos demo funcionando end-to-end con Pey real*

#### 1.1 Backend - Pey/CoDi Integration

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T101** | DB Schema + Models | SQLAlchemy: Transaction, WebhookEvent, Order, Product, User, Reconciliation | Backend | T005 | `alembic revision --autogenerate` genera migración limpia | Migración SQL | 🔴 PENDIENTE |
| **T102** | Pey Client Service | Wrapper HTTPX para Pey API: auth, crear cobro, consultar estado, validar webhook | Backend | T004, T101 | Unit tests mock: crear cobro → retorna QR + ref | Test output | 🔴 PENDIENTE |
| **T103** | Endpoint POST /payments/cobros | Recibe order_id, amount, currency → llama Pey → guarda Transaction → retorna QR | Backend | T102 | `curl -X POST` retorna `{qr_code, reference, expires_at}` | JSON response | 🔴 PENDIENTE |
| **T104** | Endpoint GET /payments/cobros/{ref} | Consulta estado en Pey + actualiza local → retorna estado sincronizado | Backend | T102 | Retorna `{status, confirmed_at, amount, transaction_id}` | JSON response | 🔴 PENDIENTE |
| **T105** | Webhook Receiver POST /webhooks/pey | Valida HMAC-SHA256, idempotencia (event_id UNIQUE), procesa async, responde 200 < 5s | Backend | T101 | 100 webhooks simulados: 0 dup, 0 invalid sig, 0 timeout | Test report | 🔴 PENDIENTE |
| **T106** | Webhook Processor Background | Actualiza Transaction, Order, dispara notificación, conciliación automática | Backend | T105 | Transacción `confirmed` → Order `paid` → Notification creada | DB state | 🔴 PENDIENTE |
| **T107** | Conciliación Automática | Match `transaction_id` (Pey) ↔ `order_id` (interno) → ReconciliationRecord | Backend | T106 | 100% match en tests, 0 manuales | Reconciliation table | 🟡 PENDIENTE |
| **T108** | Deploy + Ngrok | Railway/Render/Fly.io + ngrok túnel público para webhook | DevOps | T103 | URL pública `https://xxx.ngrok-free.app/webhooks/pey` accesible | Ngrok dashboard | 🔴 PENDIENTE |

#### 1.2 Frontend - Flujos Demo

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T109** | Página Payments Real | `/payments`: lista transacciones reales, botón "Nuevo Cobro" → modal amount → muestra QR | Frontend | T103, T107 | QR renderizado, polling cada 3s actualiza estado | Video/gif | 🔴 PENDIENTE |
| **T110** | QR Component + Polling | Componente `CoDiQR` con polling configurable, estados: pending/confirmed/failed/expired | Frontend | T104 | Auto-actualiza al recibir webhook (via polling) | Video/gif | 🔴 PENDIENTE |
| **T111** | Webhook Log UI | `/payments/webhooks`: tabla eventos recibidos, payload, validación, processing status | Frontend | T105 | Muestra webhooks reales con firma verificada | Screenshot | 🟡 PENDIENTE |
| **T112** | Flujo Afiliado: Producto → Landing | En `Products.tsx`: botón "Generar Landing" → crea landing page mock → redirect con tracking | Frontend | T007 | Landing generada con `?subid={tracking}` | URL landing | 🔴 PENDIENTE |
| **T113** | Tracking Click + Lead Capture | Landing page: captura click, crea Lead en backend, redirect a merchant (sandbox) | Fullstack | T112 | Lead creado en DB con tracking_id, timestamp | DB + logs | 🔴 PENDIENTE |
| **T114** | Mock Postback Afiliado | Endpoint `/webhooks/affiliate/{network}` simulado → actualiza Lead → comisión estimated | Backend | T113 | Lead `converted`, comisión `estimated` en dashboard | Dashboard | 🟡 PENDIENTE |

#### 1.3 Dashboard Real

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T115** | Backend Dashboard Summary | Endpoint `GET /dashboard/summary?range=30d` agrega: ventas, comisiones, leads, conversiones, campañas | Backend | T101 | Retorna misma estructura `DashboardSummary` que mock | JSON match types | 🔴 PENDIENTE |
| **T116** | Frontend Dashboard Real | Dashboard.tsx usa `api.dashboard.getSummary` real, loading/error states | Frontend | T115 | KPIs reflejan datos reales (incluso si 0) | Screenshot | 🔴 PENDIENTE |

---

### FASE 2: DIFERENCIADORES - SEMANAS 2-3 (Si Fase 1 Completa)
*Objetivo: Demostrar inteligencia comercial real (no solo pagos)*

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T201** | Market Agent: Nicho Real | Script Python: Google Trends API / SerpAPI / Reddit API → detecta tendencia → scoring | Backend/IA | T002 | Detecta 1 nicho real con score > 70, guarda en DB | Log + DB | 🟡 PENDIENTE |
| **T202** | Market Intelligence Real | `/market-intelligence` usa datos reales de T201, no mock | Frontend | T201 | Lista nichos reales, drawer muestra análisis real | Screenshot | 🟡 PENDIENTE |
| **T203** | Affiliate Sync Awin | Awin API sandbox: sync productos, comisiones, actualiza catálogo | Backend | T008 (credenciales) | 50+ productos sincronizados, actualización diaria | DB count | 🟡 PENDIENTE |
| **T204** | Orquestador Básico | Clase `AgentOrchestrator`: route task → agent → validate → persist | Backend/IA | T002 | Ejecuta `market.analyze_niche` via delegación Qwen | Log delegación | 🟢 PENDIENTE |
| **T205** | Analytics Real | `/analytics` con datos backend: funnel real, atribución campañas | Fullstack | T115 | Conversión trackeada: landing → click → lead → commission | Screenshot | 🟢 PENDIENTE |

---

### FASE 3: POLISH & DEMO PREP - SEMANA 4
*Objetivo: Demo impecable, docs completas, plan B*

| ID | Tarea | Descripción | Responsable | Dependencias | Criterio Aceptación | Evidencia | Estado |
|----|-------|-------------|-------------|--------------|---------------------|-----------|--------|
| **T301** | Demo Script Ensayado | Guión 3 min: Intro → Market Intelligence → Producto → Landing → Pago Pey → Dashboard | PM/Team | T109, T112 | Equipo ejecuta sin errores 3 veces seguidas | Video ensayo | 🟡 PENDIENTE |
| **T302** | Plan B: Video Grabado | Grabación completa flujo happy path + logs backend | PM | T301 | Video 5 min subido a Drive/YouTube unlisted | URL video | 🟡 PENDIENTE |
| **T303** | Docs Finales | README (install, run, deploy), API docs (Swagger), Arquitectura (Mermaid), Decisiones (ADR) | Team | Todas | Repo clonado → `make run` → funciona en 5 min | Repo check | 🟡 PENDIENTE |
| **T304** | Pitch Deck | 10 slides: Problema, Solución, Arquitectura, Demo, Tracción, Ask, Equipo | PM | - | PDF listo para presentar | PDF | 🟡 PENDIENTE |
| **T305** | Edge Cases Testing | QR expirado, pago fallado, webhook duplicado, red caída, mock data fallback | QA | T109 | Todos manejados con UX graceful | Test report | 🟢 PENDIENTE |

---

### FASE 4: POST-HACKATÓN - MES 2+
*Objetivo: Producto real, escalable, multi-agente funcional*

| ID | Iniciativa | Descripción | Prioridad |
|----|------------|-------------|-----------|
| **P401** | Multi-Agent Runtime | Orchestrator + Market/Affiliate/Product Agents con prompts reales, CVA persistence | 🟢 ALTA |
| **P402** | WhatsApp Business API | Cloud API integration: templates, webhooks, session management | 🟢 ALTA |
| **P403** | Workflow Engine | Visual builder (React Flow) + execution engine (temporal.io or custom) | 🟡 MEDIA |
| **P404** | Chat Agent + RAG | Embeddings catálogo + vector DB (pgvector) + recommendation chat | 🟢 ALTA |
| **P405** | HTTP 402 (x402) Middleware | Monetizar API insights mercado: `402 Payment Required` + Pey | 🟡 MEDIA |
| **P406** | Multi-tenant / SaaS | Organizations, billing, white-label, API keys para partners | 🟡 MEDIA |
| **P407** | Advanced Analytics | ML attribution, cohort analysis, predictive LTV, anomaly detection | 🟢 ALTA |
| **P408** | Mobile App (PWA/React Native) | Dashboard móvil para comerciantes afiliados | 🔵 BAJA |

---

## 3. DEPENDENCIAS CRÍTICAS (Critical Path)

```
T001 (Git) 
    → T005 (Backend Skeleton)
        → T101 (DB Schema)
            → T102 (Pey Client)
                → T103 (POST /cobros) ──┬──→ T109 (FE Payments)
                → T104 (GET /cobros) ───┤
                → T105 (Webhook) ───────┼──→ T110 (QR Polling)
                    → T106 (Processor) ─┤
                        → T107 (Reconcile) 
                            → T108 (Deploy+Ngrok) ──→ T109, T110, T111

T004 (Pey Creds) ──────────────────────────────────────→ T102 (Mock si no)

T006 (Vite Proxy) ─────────────────────────────────────→ T007 (No Mock)
    → T115 (Backend Dashboard) ──→ T116 (FE Dashboard)

T112 (Afiliado Landing) ──→ T113 (Tracking) ──→ T114 (Postback)
```

**Ruta Crítica Mínima:** T001 → T005 → T101 → T102 → T103 → T105 → T108 → T109 → T110
**Tiempo Mínimo Estimado:** 10-12 días hábiles con foco exclusivo

---

## 4. RECURSOS Y ASIGNACIÓN

| Rol | Fases 0-1 | Fases 2-3 | Fases 4+ |
|-----|-----------|-----------|----------|
| **PM / Architect** | 50% (coord, decisions, Pey creds, MVP scope) | 30% (priorización, demo prep) | 40% (roadmap, stakeholders) |
| **Backend Lead** | 100% (FastAPI, Pey, DB, webhooks, deploy) | 50% (Market Agent, Affiliate sync) | 60% (Agents runtime, SaaS) |
| **Frontend Lead** | 80% (Proxy, Payments UI, Dashboard real, Afiliado flow) | 50% (Market Intelligence real, Analytics) | 40% (Chat UI, Workflow builder, PWA) |
| **IA Lead** | 20% (Ollama verify, CVA verify) | 80% (Market Agent, Orchestrator, Delegation) | 100% (Multi-agent, RAG, ML) |
| **DevOps / QA** | 30% (Deploy, Ngrok, Testing webhooks) | 50% (E2E tests, Demo rehearsal, Video) | 40% (CI/CD, Monitoring, Scale) |

---

## 5. HITOS Y GO/NO-GO DECISIONS

| Hito | Fecha Límite | Criterio Go | Acción No-Go |
|------|--------------|-------------|--------------|
| **H0: Fundación Lista** | 2024-12-20 | Git + Backend running + Pey creds (o mock plan) + Vite proxy | **Cancelar hackatón** / Pivot a solo frontend demo |
| **H1: Pey/CoDi E2E Funcional** | 2025-01-10 | QR generado → Pago sandbox → Webhook → UI update | **Solo flujo afiliado** para demo (menos impacto) |
| **H2: Dual Demo Funcional** | 2025-01-24 | Ambos flujos (afiliado + Pey) corriendo sin errores | **Priorizar Pey** (requisito obligatorio), afiliado como bonus |
| **H3: Demo Ready** | 2025-01-31 | Script ensayado 3x, video grabado, docs completas | **Cortar features**, solo happy path, video backup |

---

## 6. BUDGET Y COSTOS ESTIMADOS (Hackatón)

| Concepto | Costo | Notas |
|----------|-------|-------|
| **Pey Sandbox** | $0 | Gratis para developers |
| **Hosting Backend (Railway/Render)** | $0-5/mes | Tier gratis suficiente |
| **Ngrok (túnel webhook)** | $0 | Gratis con límites |
| **APIs Externas (SerpAPI, Awin)** | $0-50 | Sandbox gratis, producción pay-per-use |
| **Dominio/SSL** | $0 | Vercel/Netlify + Railway incluyen |
| **Herramientas IA (Ollama local)** | $0 | Hardware propio |
| **Total Estimado** | **$0-50** | **Costo cerca de cero** |

---

## 7. COMUNICACIÓN Y TRACKING

| Herramienta | Uso |
|-------------|-----|
| **GitHub Issues** | Tracking tareas (T001-T305), bugs, PRs |
| **GitHub Projects (Kanban)** | Sprint board: Backlog → Ready → In Progress → Review → Done |
| **Daily Standup** | 15 min, async via issue comments o sync call |
| **Weekly Review** | Viernes 30 min: matriz riesgos, hitos, decisiones |
| **Demo Rehearsal** | Martes/Jueves 30 min: run through + feedback |

---

**PRÓXIMA ACCIÓN:** Autorización para ejecutar **Fase 0 (T001-T008)** esta semana.
**Decisión Requerida:** ¿Monorepo (frontend+backend en este repo) o repo separado para backend?
**Recomendación:** Monorepo para velocidad hackatón (`/backend` folder aquí mismo).