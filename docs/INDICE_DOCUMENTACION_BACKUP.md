# ÍNDICE MAESTRO DE DOCUMENTACIÓN - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2024-12-14  
**Versión:** 1.0  
**Propósito:** Navegación única para toda la documentación del proyecto. Fuente de verdad por tema.

---

## 1. DOCUMENTOS FUNDAMENTALES (Generados en NEXUS-000)

| Documento | Ruta | Descripción | Estado | Última Actualización |
|-----------|------|-------------|--------|---------------------|
| **Informe Auditoría Integral** | `docs/INFORME_AUDITORIA_NEXUS_000.md` | Resumen ejecutivo, hallazgos, riesgos, roadmap, conclusión | ✅ Completo | 2024-12-14 |
| **Inventario Repositorio** | `docs/INVENTARIO_REPOSITORIO.md` | Árbol completo archivos, 23 archivos fuente, 6500+ líneas | ✅ Completo | 2024-12-14 |
| **Inventario Técnico** | `docs/INVENTARIO_TECNICO.md` | Stack, configs, dependencias, arquitectura código, compatibilidad | ✅ Completo | 2024-12-14 |
| **Estado Módulos** | `docs/ESTADO_MODULOS.md` | Matriz 66 sub-módulos × 9 categorías, 20% funcional real | ✅ Completo | 2024-12-14 |
| **Análisis Competitivo** | `docs/ANALISIS_COMPETITIVO.md` | 6 ganadores hackatones 2024, matriz comparativa, diferenciación | ✅ Completo | 2024-12-14 |
| **Análisis Hackatón** | `docs/ANALISIS_HACKATON.md` | Requisitos, gaps, circuitos afiliado/comercio, checklist demo | ✅ Completo | 2024-12-14 |
| **Arquitectura Multiagente** | `docs/ARQUITECTURA_MULTIAGENTE.md` | Estado actual (solo tipos), protocolo delegación, recursos, plan | ✅ Completo | 2024-12-14 |
| **Auditoría CVA** | `docs/AUDITORIA_CVA.md` | Verificación CVA/Obsidian (no detectado), fallback plan | ✅ Completo | 2024-12-14 |
| **Matriz Riesgos** | `docs/MATRIZ_RIESGOS.md` | 25 riesgos, 5 críticos, planes mitigación, tracking | ✅ Completo | 2024-12-14 |
| **Roadmap Priorizado** | `docs/ROADMAP_PRIORIZADO.md` | 4 fases, 35 tareas, critical path, hitos go/no-go | ✅ Completo | 2024-12-14 |
| **Decisiones Pendientes** | `docs/DECISIONES_PENDIENTES.md` | 16 decisiones (5 críticas, 5 importantes, 6 arquitectura/producto) | ✅ Completo | 2024-12-14 |
| **Índice Documentación** | `docs/INDICE_DOCUMENTACION.md` | **Este archivo** | ✅ Completo | 2024-12-14 |

---

## 2. DOCUMENTOS DE REFERENCIA TÉCNICA (Código Fuente)

| Tema | Archivo(s) Clave | Descripción |
|------|------------------|-------------|
| **Tipos de Dominio** | `src/types/index.ts` | 2500+ líneas, 80+ interfaces: Money, Agent, Transaction, Market, Affiliate, etc. |
| **API Client** | `src/services/apiClient.ts` | Axios singleton, 8 dominios endpoints tipados, interceptors auth/error |
| **Mock Data** | `src/services/mockData.ts` | 90KB datos realistas: dashboard, market, products, agents, analytics, users |
| **Routing** | `src/App.tsx` | 35+ rutas, 3 reales + 32 placeholders |
| **Layout Principal** | `src/layouts/MainLayout.tsx` | Sidebar, header, notificaciones, responsive, user profile mock |
| **Páginas Implementadas** | `src/pages/Dashboard.tsx`<br>`src/pages/MarketIntelligence.tsx`<br>`src/pages/Products.tsx` | 3 páginas funcionales con mock data (1350+ líneas combinadas) |
| **Componentes UI** | `src/components/ui/*.tsx` | 12 componentes: Button, KpiCard, InsightCard, StatusBadge, DataTable, etc. |
| **Gráficas** | `src/components/charts/index.tsx` | LineChart, PieChart, ComposedChart (Recharts) |
| **Hooks** | `src/hooks/index.ts` | 10 hooks: sidebar, debounce, localStorage, confirm, async, pagination, sort, media, clickOutside, keyboard |
| **Formateadores** | `src/utils/formatters.ts` | Money, dates, numbers, percentages, truncate, initials, compact |
| **Design System** | `src/index.css` | Tailwind v4 @theme: colors, typography, spacing, shadows, animations, components |
| **Config Vite** | `vite.config.ts` | Mínimo: solo plugin react() |
| **Config TypeScript** | `tsconfig.app.json` | Strict, path aliases @/*, React JSX |
| **Variables Entorno** | `.env`, `.env.example` | API URL, mock mode, feature flags, credenciales placeholders |

---

## 3. MAPA TEMÁTICO - FUENTE DE VERDAD POR TEMA

| Tema | Documento Principal | Documentos Soporte | Código Fuente |
|------|---------------------|-------------------|---------------|
| **Visión y Alcance** | `INFORME_AUDITORIA_NEXUS_000.md` (Resumen Ejecutivo) | `ROADMAP_PRIORIZADO.md` (Fases), `DECISIONES_PENDIENTES.md` (DEC-005, DEC-014) | - |
| **Arquitectura General** | `INVENTARIO_TECNICO.md` (Stack, Patterns) | `ARQUITECTURA_MULTIAGENTE.md` (IA), `ANALISIS_HACKATON.md` (Circuitos) | `src/types/index.ts`, `src/services/apiClient.ts` |
| **Estado Implementación** | `ESTADO_MODULOS.md` (Matriz 66 submódulos) | `INFORME_AUDITORIA_NEXUS_000.md` (Resumen), `INVENTARIO_REPOSITORIO.md` | `src/pages/`, `src/components/` |
| **Backend / API** | `ANALISIS_HACKATON.md` (Gap analysis, endpoints) | `ROADMAP_PRIORIZADO.md` (T101-T108), `DECISIONES_PENDIENTES.md` (DEC-002,003,006,007) | `src/services/apiClient.ts` (contratos) |
| **Pey/CoDi Integration** | `ANALISIS_HACKATON.md` (Circuitos, Requisitos) | `ROADMAP_PRIORIZADO.md` (T102-T108), `MATRIZ_RIESGOS.md` (R-001,003,006) | `src/types/index.ts` (Transaction, WebhookEvent, PeyPaymentRequest) |
| **Afiliados / Catálogo** | `ESTADO_MODULOS.md` (Sección B, C) | `ANALISIS_COMPETITIVO.md` (Diferenciación), `ROADMAP_PRIORIZADO.md` (T112-T114) | `src/pages/Products.tsx`, `src/types/index.ts` (AffiliateProduct, Network) |
| **Market Intelligence** | `ESTADO_MODULOS.md` (Sección A) | `ROADMAP_PRIORIZADO.md` (T201-T202), `ARQUITECTURA_MULTIAGENTE.md` (Market Agent) | `src/pages/MarketIntelligence.tsx`, `src/types/index.ts` (NicheOpportunity, MarketAnalysis) |
| **Agentes IA** | `ARQUITECTURA_MULTIAGENTE.md` (Estado, Protocolo, Plan) | `ESTADO_MODULOS.md` (Sección I), `AUDITORIA_CVA.md` (Persistencia) | `src/types/index.ts` (Agent, AgentCapability, CollaborationEdge) |
| **Analytics / Dashboard** | `ESTADO_MODULOS.md` (Sección H) | `ROADMAP_PRIORIZADO.md` (T115-T116, T205), `INVENTARIO_TECNICO.md` (Recharts) | `src/pages/Dashboard.tsx`, `src/components/charts/`, `src/types/index.ts` (AnalyticsOverview) |
| **Frontend / UI** | `INVENTARIO_TECNICO.md` (Stack, Component Library) | `INVENTARIO_REPOSITORIO.md` (Componentes detalle) | `src/components/ui/`, `src/index.css`, `src/hooks/` |
| **Riesgos y Bloqueos** | `MATRIZ_RIESGOS.md` (25 riesgos, tracking) | `INFORME_AUDITORIA_NEXUS_000.md` (Top 5), `ROADMAP_PRIORIZADO.md` (Hitos go/no-go) | - |
| **Decisiones Técnicas** | `DECISIONES_PENDIENTES.md` (16 decisiones) | `ROADMAP_PRIORIZADO.md` (Deadlines), `ANALISIS_HACKATON.md` (Constraints) | - |
| **Competencia** | `ANALISIS_COMPETITIVO.md` (6 proyectos, matriz) | `INFORME_AUDITORIA_NEXUS_000.md` (Conclusiones) | - |
| **CVA / Persistencia** | `AUDITORIA_CVA.md` (Estado, Fallback) | `ARQUITECTURA_MULTIAGENTE.md` (Política persistencia) | - |

---

## 4. DOCUMENTOS POR FASE DE VIDA

### Fase 0: Fundación (Esta Semana)
- `DECISIONES_PENDIENTES.md` → DEC-001 a DEC-005
- `ROADMAP_PRIORIZADO.md` → Fase 0 (T001-T008)
- `MATRIZ_RIESGOS.md` → R-001 a R-005, R-009, R-010
- `AUDITORIA_CVA.md` → Verificación T003

### Fase 1: MVP Hackatón (Semanas 1-2)
- `ROADMAP_PRIORIZADO.md` → Fase 1 (T101-T116)
- `ANALISIS_HACKATON.md` → Checklist demo, Circuitos, Evidencias
- `MATRIZ_RIESGOS.md` → R-006, R-007, R-008, R-013
- `DECISIONES_PENDIENTES.md` → DEC-006 a DEC-010

### Fase 2: Diferenciadores (Semanas 2-3)
- `ROADMAP_PRIORIZADO.md` → Fase 2 (T201-T205)
- `ARQUITECTURA_MULTIAGENTE.md` → T204 Orquestador
- `ESTADO_MODULOS.md` → Secciones A, B, I (objetivos)
- `ANALISIS_COMPETITIVO.md` → Validar diferenciación real

### Fase 3: Polish & Demo (Semana 4)
- `ROADMAP_PRIORIZADO.md` → Fase 3 (T301-T305)
- `ANALISIS_HACKATON.md` → Demo script, Plan B video, Pitch deck
- `MATRIZ_RIESGOS.md` → R-013 Demo falla, R-015 Mock data ethics

### Fase 4+: Post-Hackatón
- `ROADMAP_PRIORIZADO.md` → Fase 4 (P401-P408)
- `ARQUITECTURA_MULTIAGENTE.md` → Implementación completa
- `DECISIONES_PENDIENTES.md` → DEC-011 a DEC-016
- `ANALISIS_COMPETITIVO.md` → Oportunidades long-term

---

## 5. CONVENCIONES Y ESTÁNDARES

### 5.1 Naming de Documentos
```
{PREFIJO}_{TEMA}.md
Prefijos:
- INFORME_        → Reportes de auditoría/análisis
- INVENTARIO_     → Catálogos exhaustivos
- ESTADO_         → Matrices de estado
- ANALISIS_       → Estudios comparativos/técnicos
- ARQUITECTURA_   → Diseño sistema/IA
- AUDITORIA_      → Verificaciones específicas
- MATRIZ_         → Tablas de decisión/riesgo
- ROADMAP_        → Planes temporales
- DECISIONES_     → Registro decisiones
- INDICE_         → Navegación
```

### 5.2 Frontmatter Requerido (YAML)
```yaml
---
title: "TÍTULO DESCRIPTIVO"
date: "YYYY-MM-DD"
version: "X.Y"
status: "DRAFT | REVIEW | APPROVED | DEPRECATED"
owner: "Rol/Persona"
tags: ["tag1", "tag2"]
related: ["docs/OTRO_DOC.md", "src/archivo.ts"]
---
```

### 5.3 Ubicación Estándar
```
docs/                          # Documentación proyecto (este índice)
├── architecture/              # ADRs, diagramas (futuro)
├── decisions/                 # ADRs individuales (futuro)
├── specs/                     # Especificaciones funcionales (futuro)
└── *.md                       # Documentos principales (actual)
```

### 5.4 Actualización y Versionado
- **Trigger**: Cambio en código que afecta docs, decisión aprobada, hito completado, riesgo materializado
- **Responsable**: Owner del documento (ver tabla 1)
- **Proceso**: Editar → Commit con mensaje `docs: update {archivo} - {motivo}` → PR si mayor
- **Historial**: Git log es source of truth. No duplicar changelog en doc.

---

## 6. BÚSQUEDA RÁPIDA - PALABRAS CLAVE

| Palabra Clave | Documentos Relevantes |
|---------------|----------------------|
| "backend" | `INVENTARIO_TECNICO.md`, `ANALISIS_HACKATON.md`, `ROADMAP_PRIORIZADO.md`, `DECISIONES_PENDIENTES.md` |
| "pey" / "codi" | `ANALISIS_HACKATON.md`, `ROADMAP_PRIORIZADO.md`, `MATRIZ_RIESGOS.md`, `ESTADO_MODULOS.md` |
| "afiliado" / "affiliate" | `ESTADO_MODULOS.md`, `ANALISIS_COMPETITIVO.md`, `ROADMAP_PRIORIZADO.md`, `ANALISIS_HACKATON.md` |
| "agente" / "agent" / "ia" | `ARQUITECTURA_MULTIAGENTE.md`, `ESTADO_MODULOS.md`, `AUDITORIA_CVA.md`, `DECISIONES_PENDIENTES.md` |
| "riesgo" / "risk" | `MATRIZ_RIESGOS.md`, `INFORME_AUDITORIA_NEXUS_000.md`, `ROADMAP_PRIORIZADO.md` |
| "demo" / "hackaton" | `ANALISIS_HACKATON.md`, `ROADMAP_PRIORIZADO.md`, `MATRIZ_RIESGOS.md`, `INFORME_AUDITORIA_NEXUS_000.md` |
| "competencia" / "competidor" | `ANALISIS_COMPETITIVO.md`, `INFORME_AUDITORIA_NEXUS_000.md` |
| "cva" / "obsidian" / "memoria" | `AUDITORIA_CVA.md`, `ARQUITECTURA_MULTIAGENTE.md` |
| "mock" / "demo data" | `INFORME_AUDITORIA_NEXUS_000.md`, `ESTADO_MODULOS.md`, `INVENTARIO_REPOSITORIO.md`, `MATRIZ_RIESGOS.md` |
| "typescript" / "types" | `INVENTARIO_TECNICO.md`, `INVENTARIO_REPOSITORIO.md`, `DECISIONES_PENDIENTES.md` |
| "deploy" / "hosting" | `ROADMAP_PRIORIZADO.md`, `DECISIONES_PENDIENTES.md`, `ANALISIS_HACKATON.md` |

---

## 7. VERIFICACIÓN DE INTEGRIDAD

### Checklist Última Auditoría (2024-12-14)

- [x] 12 documentos principales generados en `docs/`
- [x] Todos referencian código fuente real (rutas absolutas)
- [x] Matriz riesgos cubre Top 5 críticos con planes
- [x] Roadmap tiene critical path y hitos go/no-go
- [x] Decisiones pendientes separadas por criticidad y fase
- [x] Análisis competitivo cubre 6 proyectos referencia
- [x] Estado módulos clasifica 66 sub-módulos con criterios NEXUS-000
- [x] Inventario técnico valida dependencias usadas vs instaladas
- [x] Auditoría CVA documenta estado real (no detectado) + fallback
- [x] Arquitectura multiagente distingue especificación vs implementación
- [x] Índice maestro (este archivo) navega todo

### Próxima Verificación
**Fecha:** Tras completar Fase 0 (2024-12-20 estimado)  
**Responsable:** PM + Tech Leads  
**Criterio:** Actualizar estados, mover decisiones tomadas, agregar ADRs, versionar docs

---

## 8. ACCESO RÁPIDO - ENLACES RELATIVOS

```
docs/
├── INFORME_AUDITORIA_NEXUS_000.md
├── INVENTARIO_REPOSITORIO.md
├── INVENTARIO_TECNICO.md
├── ESTADO_MODULOS.md
├── ANALISIS_COMPETITIVO.md
├── ANALISIS_HACKATON.md
├── ARQUITECTURA_MULTIAGENTE.md
├── AUDITORIA_CVA.md
├── MATRIZ_RIESGOS.md
├── ROADMAP_PRIORIZADO.md
├── DECISIONES_PENDIENTES.md
└── INDICE_DOCUMENTACION.md  ← ESTE ARCHIVO
```

---

**Última actualización:** 2024-12-14  
**Próxima revisión programada:** 2024-12-20 (post Fase 0)  
**Owner:** PM / Architect  
**Estado:** ✅ BASELINE COMPLETA - LISTO PARA FASE 0