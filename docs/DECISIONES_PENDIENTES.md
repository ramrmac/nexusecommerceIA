# DECISIONES PENDIENTES - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2024-12-14  
**Estado:** Requieren autorización humana para proceder  
**Formato:** ID, Descripción, Opciones, Recomendación, Impacto, Deadline

---

## 1. DECISIONES CRÍTICAS (Bloquean Inicio Fase 0)

### DEC-001: Estructura de Repositorio - Monorepo vs Multi-repo
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | ¿Frontend + Backend en un solo repo (monorepo) o repos separados? |
| **Opciones** | **A) Monorepo**: `/frontend` (actual) + `/backend` en mismo repo. Ventajas: atomic commits, shared types, deploy simple, CI único. Desventajas: coupling, build time. **B) Multi-repo**: `nexus-frontend` + `nexus-backend` + `nexus-shared-types`. Ventajas: independencia, equipos separados, deploy independiente. Desventajas: versionado types, CI complejo, overhead inicial. |
| **Recomendación** | **A) Monorepo** para hackatón (velocidad). Migrar a multi-repo post-hackatón si escala. |
| **Impacto** | Define estructura carpetas, CI/CD, shared types strategy, deploy |
| **Deadline** | **2024-12-15** (antes de T005 Backend Skeleton) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-002: Backend Framework Confirmation - FastAPI vs Alternativas
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Confirmar FastAPI como backend framework (implicado por `VITE_API_BASE_URL=http://localhost:8000/api/v1`) |
| **Opciones** | **A) FastAPI**: Moderno, async nativo, OpenAPI auto, Pydantic, gran ecosistema. **B) Node/Express/NestJS**: Mismo lenguaje frontend, shared types nativo, equipo fullstack único. **C) Go/Fiber**: Performance, single binary, pero curva aprendizaje. |
| **Recomendación** | **A) FastAPI**. Mejor para: async webhooks, Pey integration, OpenAPI para frontend types, Python ecosystem para IA/ML futuro. |
| **Impacto** | Stack backend, hiring, libraries, deployment |
| **Deadline** | **2024-12-15** |
| **Autorización** | ⬜ PENDIENTE |

### DEC-003: Base de Datos - PostgreSQL vs SQLite vs Otros
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Motor de base de datos para desarrollo y producción |
| **Opciones** | **A) PostgreSQL**: Estándar producción, JSONB, concurrent, robusto. **B) SQLite**: Zero-config, file-based, ideal dev/local, pero no concurrente. **C) PostgreSQL (prod) + SQLite (dev/test)**: Mejor de ambos, requiere dual config. **D) Supabase/Neon/PlanetScale**: Managed Postgres, gratis tier, pero vendor lock-in. |
| **Recomendación** | **C) PostgreSQL + SQLite**. Dev: SQLite (rápido, sin Docker). Prod: PostgreSQL (Railway/Render/Neon). SQLAlchemy abstrae diferencias. |
| **Impacto** | Schema, migraciones, testing, deployment, costos |
| **Deadline** | **2024-12-16** (antes de T101 DB Schema) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-004: Autenticación y Autorización - Estrategia MVP
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Cómo manejar auth en MVP hackatón (jugadores: usuarios internos, webhooks Pey, APIs afiliados) |
| **Opciones** | **A) Sin auth real MVP**: Headers `X-Demo-Mode`, API keys simples, focus en funcionalidad core. **B) JWT + Roles básico**: Access/refresh tokens, roles (admin/operator/viewer), middleware FastAPI. **C) OAuth2/OIDC (Keycloak/Auth0)**: Completo pero overkill para MVP. **D) API Keys por servicio**: `PEY_WEBHOOK_KEY`, `AFFILIATE_SYNC_KEY`, `FRONTEND_KEY` - simple y efectivo. |
| **Recomendación** | **D) API Keys por servicio** para hackatón. Frontend usa `VITE_API_KEY`. Webhooks validan signature + API key. Post-hackatón → JWT + OAuth. |
| **Impacto** | Seguridad, middleware, frontend integration, webhook validation |
| **Deadline** | **2024-12-18** (antes de T105 Webhook Receiver) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-005: MVP Scope - Definición Formal por Escrito
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Documento `MVP_SCOPE.md` que define EXACTAMENTE qué está dentro y fuera del MVP hackatón |
| **Contenido Requerido** | 1. Flujos obligatorios (2): Afiliado + Pey/CoDi. 2. Pantallas mínimas por flujo. 3. APIs mínimas por flujo. 4. Lista explícita EXCLUIDA (WhatsApp, Workflows, Chatbots, Multi-agente runtime, Marketplace, POS, Colectas, CLI, Multi-sucursal, Inventario, Logística). 5. Criterios de aceptación por flujo. 6. Definition of Done para demo. |
| **Recomendación** | Redactar y firmar por todo el equipo. Cualquier feature fuera de scope = NO se codea. |
| **Impacto** | Evita scope creep (R-005), alinea expectativas, base para go/no-go |
| **Deadline** | **2024-12-15** (T008) |
| **Autorización** | ⬜ PENDIENTE |

---

## 2. DECISIONES TÉCNICAS IMPORTANTES (Fase 1)

### DEC-006: Shared Types Strategy - Monorepo Implementation
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Cómo compartir tipos TypeScript entre frontend y backend (FastAPI → Pydantic → TypeScript) |
| **Opciones** | **A) Manual**: Copiar `types/index.ts` → backend `schemas/` manualmente. **B) OpenAPI → TypeScript**: FastAPI genera OpenAPI → `openapi-typescript` genera types en frontend. **C) Pydantic → TypeScript**: `pydantic2ts` o `datamodel-code-generator` desde modelos Pydantic. **D) Shared Package**: `packages/shared-types` publicado como npm package interno. |
| **Recomendación** | **B) OpenAPI → TypeScript** para hackatón. FastAPI ya genera `/openapi.json`. Script `npm run generate:types` en frontend. Simple, automatizable, single source of truth = Pydantic models. |
| **Impacto** | Developer experience, type safety, refactoring safety, CI |
| **Deadline** | **2024-12-19** (antes de T109 FE Payments integration) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-007: Webhook Security - HMAC vs mTLS vs IP Whitelist
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Cómo validar que webhooks vienen realmente de Pey (y no atacantes) |
| **Opciones** | **A) HMAC-SHA256**: Pey firma payload con secret compartido. Estándar, probado. **B) mTLS**: Certificados mutuos. Más seguro, pero complejidad operacional alta. **C) IP Whitelist**: Solo aceptar de IPs Pey. Frágil (IPs cambian). **D) HMAC + Timestamp + Replay Protection**: HMAC + `X-Pey-Timestamp` (max 5min) + `event_id` idempotencia. |
| **Recomendación** | **D) HMAC + Timestamp + Idempotencia**. Lo que exige Pey estándar. Implementar en T105. |
| **Impacto** | Seguridad financiera, compliance, arquitectura webhook |
| **Deadline** | **2024-12-20** (antes de T105 implementation) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-008: Deployment Target - Railway vs Render vs Fly.io vs VPS
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Dónde deployar backend para hackatón (necesita URL pública para webhook Pey) |
| **Opciones** | **A) Railway**: GitHub deploy automático, PostgreSQL incluido, $5/mes, simple. **B) Render**: Similar, free tier web service + PostgreSQL (limitado). **C) Fly.io**: Edge deploy, más control, gratis tier generoso. **D) VPS (DigitalOcean/Hetzner) + Docker + Nginx**: Control total, $4-6/mes, más ops. **E) Local + Ngrok/Cloudflare Tunnel**: Gratis, pero inestable para demo. |
| **Recomendación** | **A) Railway** para hackatón. Deploy en 2 min, DB incluida, logs, metrics, custom domain gratis. Backup: Render. |
| **Impacto** | Disponibilidad webhook, latencia, costos, facilidad demo |
| **Deadline** | **2024-12-22** (T108 Deploy) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-009: Mock Pey Server - Implementar vs Solo Credenciales Reales
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Si credenciales Pey tardan, ¿implementar mock server local que simule API Pey? |
| **Opciones** | **A) Sí, Mock Server**: FastAPI app aparte en `:8001` que simula `/cobros`, `/webhooks`, estados. Permite desarrollo paralelo frontend/backend sin credenciales. **B) No, Esperar Credenciales**: Bloquea desarrollo si delay > 1 semana. **C) Híbrido**: Mock simple (JSON estático) para frontend, backend espera credenciales. |
| **Recomendación** | **A) Sí, Mock Server**. Inversión 2-3 horas, desbloquea desarrollo completo. Spec: replicar exactamente respuestas Pey sandbox documentadas. |
| **Impacto** | Velocidad desarrollo, paralelismo, independencia credenciales |
| **Deadline** | **2024-12-16** (paralelo a T101) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-010: TypeScript Version - Downgrade 7 Beta → 5.6 LTS
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | TypeScript 7 beta (~7.0.2) en package.json - riesgo breaking changes |
| **Opciones** | **A) Downgrade a 5.6 LTS**: Estable, probado, compatible React 19. **B) Mantener 7 Beta**: Acceso a features nuevas (isolatedDeclarations, etc), riesgo builds rotos. **C) Pin exacto**: `"typescript": "7.0.2"` (sin tilde) para evitar auto-update. |
| **Recomendación** | **A) Downgrade a 5.6 LTS**. Cero beneficio de TS7 para este proyecto, alto riesgo. Cambio: `"typescript": "~5.6.0"` + `npm install`. |
| **Impacto** | Build stability, CI reliability, developer experience |
| **Deadline** | **2024-12-15** (inmediato) |
| **Autorización** | ⬜ PENDIENTE |

---

## 3. DECISIONES ARQUITECTÓNICAS (Fase 2+)

### DEC-011: Multi-Agent Runtime - Build vs Buy vs Defer
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Implementar orquestador multi-agente propio vs usar framework (LangGraph, CrewAI, AutoGen) vs deferir |
| **Opciones** | **A) Build Own**: Control total, ligero, integrado con CVA/types propios. Esfuerzo alto. **B) LangGraph (LangChain)**: Grafo estado, streaming, checkpoints, testing. Maduro, pero dependencia pesada. **C) CrewAI**: Role-based, simple, pero menos control flujo. **D) AutoGen**: Microsoft, multi-agent chat, bueno para code gen. **E) Deferir Post-Hackatón**: No bloquear MVP. |
| **Recomendación** | **E) Deferir Post-Hackatón**. Para MVP: cero código multi-agente runtime. Solo tipos existentes. Post-hackatón evaluar LangGraph vs Build. |
| **Impacto** | Arquitectura IA, dependencias, tiempo desarrollo, mantenimiento |
| **Deadline** | **2025-02-01** (post-hackatón) |
| **Autorización** | ⬜ PENDIENTE (Confirmar defer) |

### DEC-012: CVA/Obsidian Integration - Integrar vs Fallback
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Tras verificación (AUDITORIA_CVA.md), ¿integrar CVA real o usar fallback Markdown+Git? |
| **Opciones** | **A) Integrar CVA Completo**: Si funcional y permisos OK. Valor: búsqueda semántica, continuidad real. **B) Fallback Markdown+Git**: `docs/memory/` + grep + index.json. Cero deps, funciona ya, versionado. **C) Híbrido**: CVA para lectura/búsqueda, Git para escritura/historial. |
| **Recomendación** | **B) Fallback Markdown+Git** para hackatón. CVA = nice-to-have post-hackatón. Riesgo: CVA no funciona → tiempo perdido. |
| **Impacto** | Persistencia conocimiento, continuidad sesiones, herramienta IA |
| **Deadline** | **2024-12-20** (tras verificación T003) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-013: HTTP 402 (x402) - Implementar para Monetización API
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Implementar middleware HTTP 402 Payment Required (estándar x402) para monetizar APIs propias (ej. Market Intelligence API) |
| **Opciones** | **A) Sí, Post-Hackatón**: Diferenciador técnico fuerte (como Nonco). Requiere Pey + middleware. **B) No**: Fuera de scope core afiliado. Complejidad adicional. **C) Solo Documentar**: Preparar arquitectura para añadir luego. |
| **Recomendación** | **C) Solo Documentar** en ADR. Implementar cuando haya API con demanda real de monetización. |
| **Impacto** | Modelo negocio, arquitectura pagos, posicionamiento técnico |
| **Deadline** | **2025-03-01** |
| **Autorización** | ⬜ PENDIENTE |

---

## 4. DECISIONES DE PRODUCTO/NEGOCIO

### DEC-014: Circuito Principal - Afiliado vs Comercio Directo
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | ¿Cuál es el flujo "hero" para demo y go-to-market? |
| **Opciones** | **A) Afiliado Primario**: Nexus = inteligencia + automatización para afiliados. Pagos = redirección. No tocamos dinero. **B) Comercio Directo Primario**: Nexus = platform para comerciantes con Pey/CoDi. Tocamos flujo cobro (no fondos). **C) Dual Igual**: Ambos igual de importantes, demo muestra los dos. |
| **Recomendación** | **A) Afiliado Primario** para hackatón. Diferenciador: "Inteligencia para afiliados". Pey/CoDi = "también podemos cobrar directo si eres comerciante". Alineado con visión Nexus. |
| **Impacto** | Positioning, demo flow, resource allocation, pitch deck |
| **Deadline** | **2024-12-15** (MVP Scope) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-015: Redes Afiliadas Iniciales - Awin vs Amazon vs Ambas
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Qué redes integrar primero para catálogo real |
| **Opciones** | **A) Solo Awin**: API robusta, sandbox disponible, muchos merchants latam. **B) Solo Amazon Associates**: PA-API requiere aprobación (semanas), pero marca conocida. **C) Ambas (Mock + Real)**: Awin real, Amazon mock hasta aprobación. **D) Solo Mock**: Para hackatón, catálogo mock realista. |
| **Recomendación** | **C) Awin Real + Amazon Mock**. Awin sandbox accesible. Amazon PA-API tarda semanas. |
| **Impacto** | Catálogo real, comisiones reales, demo credibility |
| **Deadline** | **2024-12-18** (credenciales Awin) |
| **Autorización** | ⬜ PENDIENTE |

### DEC-016: Monetización Nexus - Fee Model
| Aspecto | Detalle |
|---------|---------|
| **Descripción** | Cómo gana dinero Nexus (post-hackatón) |
| **Opciones** | **A) % Comisión Afiliado**: 10-20% de comisión generada (align incentives). **B) Subscription SaaS**: $49-199/mes por acceso plataforma. **C) Freemium**: Gratis hasta X ventas, luego % o fee. **D) Fee por Transacción Pey**: % sobre cobros directos. **E) Híbrido**: Afiliado = % comisión; Comercio = subscription + % transacción. |
| **Recomendación** | **E) Híbrido** definitorio. Pero **NO DECIDIR AHORA**. Documentar hipótesis en ADR. Validar con usuarios reales post-hackatón. |
| **Impacto** | Business model, pricing, legal, fiscal |
| **Deadline** | **2025-06-01** (post-validación) |
| **Autorización** | ⬜ PENDIENTE (Solo documentar hipótesis) |

---

## 5. REGISTRO DE DECISIONES TOMADAS (Para referencia)

| ID | Decisión | Fecha | Autor | Estado |
|----|----------|-------|-------|--------|
| D-001 | Stack Frontend: React 19 + TS + Vite + Tailwind 4 | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-002 | Design System: Tailwind v4 @theme (dark only) | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-003 | Routing: React Router 7, 35+ rutas predefinidas | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-004 | Mock Data Strategy: Comprehensive typed mocks | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-005 | API Client: Axios + interceptors + typed endpoints | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-006 | Component Library: 12 UI + 3 Charts custom | Pre-auditoría | Team | ✅ CONFIRMADA |
| D-007 | Types: Exhaustive domain modeling (2500+ lines) | Pre-auditoría | Team | ✅ CONFIRMADA |

---

## 6. PRÓXIMOS PASOS

1. **Revisar DEC-001 a DEC-005** en reunión de equipo (30 min)
2. **Documentar decisiones** en `docs/architecture/decisions/` (ADR format)
3. **Actualizar este archivo** con decisiones tomadas → mover a "Tomadas"
4. **Ejecutar Fase 0** con decisiones claras

**Formato ADR Sugerido:**
```markdown
# ADR-001: Monorepo Structure
## Status: Accepted
## Date: 2024-12-15
## Context: Need to decide repo structure for frontend+backend
## Decision: Monorepo with /frontend and /backend folders
## Consequences: Shared types easier, atomic commits, simpler CI
```