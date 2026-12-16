# Estado Inicial — NEXUS-005

**Fecha:** 2026-12-15  
**Fase:** NEXUS-005 — Construcción del motor comercial y validación del producto  
**Punto de partida:** NEXUS-004, NEXUS-004.1, NEXUS-004.2, NEXUS-004.3 (todos APROBADO_CON_RESTRICCIONES)  
**Estado:** EN EJECUCIÓN (Fase A — Inventario y plan de trabajo)

## 1. Estado del repositorio (verificado por inspección directa)

### Git y confirmaciones
- Último commit: `24a1635 NEXUS 004`
- Cambios sin confirmar: modificaciones en backend (auth, health, webhooks, router, config, main, models agent/payment/workflow, src componentes y páginas), nuevos archivos (services, endpoints approvals/ollama, models approval, tests, docs ENTREGABLES)
- `nexus.db` modificado (tamaño cambiado por servidor de pruebas HTTP manual)

### Backend — Endpoints montados (8 de 15 módulos)
| Módulo | Ruta | Estado |
|--------|------|--------|
| auth | /auth/* | Montado, autenticado |
| health | /health/* | Montado, público |
| products | /products | Montado, público |
| ollama | /ollama/* | Montado, público |
| approvals | /approvals/* | Montado, autenticado + roles |
| webhooks | /webhooks/pey | Montado, público |
| agents | /agents/* | Montado, autenticado |
| workflows | /workflows/* | Montado, autenticado |

### Backend — Endpoints definidos pero NO montados (7 módulos → 404)
payments, users, conversations, analytics, market, workspaces, sales

### Backend — Servicios existentes
ollama, delegation, agent_service, approval_service, auth, workflow_service

### Backend — Modelos existentes
agent, analytics, approval, audit, base, conversation, market, payment, sales, user, workflow

### Frontend
Páginas: Dashboard, Products, MarketIntelligence (todas con datos simulados + indicador de origen)
Componentes UI: Button, ConfirmModal, DataTable, DetailDrawer, InsightCard, KpiCard, States, StatusBadge
Cliente API: apiClient.ts con modo mock configurable

### Pruebas existentes
63 pruebas pasando (13 archivos de prueba)

### Documentos de diseño disponibles (docs/01_DISENO/STITCH)
COMPARATIVA_FRONTEND.md, DECISIONES_VISUALES.md, INVENTARIO_DISENOS.md, MAPA_DISENOS_COMPONENTES.md, dashboard_principal_nexus_affiliate_commerce_ai.html

### Documentos motor comercial disponibles (docs/03_MOTOR_COMERCIAL)
AGENTES_COMERCIALES.md, CAMPANAS.md, DESCUBRIMIENTO_PRODUCTOS.md, EMBUDOS.md, ESTADO_MOTOR_COMERCIAL.md, INTELIGENCIA_MERCADO.md, MODELO_RENTABILIDAD.md, OFERTAS.md, REDES_AFILIACION.md, TRACKING_ATRIBUCION.md

## 2. Riesgos conocidos (punto de partida)

| # | Riesgo | Severidad |
|---|--------|-----------|
| 1 | 7 routers no montados (404) | Alta |
| 2 | Frontend con datos simulados en Dashboard y MarketIntelligence | Media |
| 3 | No hay módulos comerciales (nichos, ofertas, campañas, landing pages, leads, conversiones) | Alta |
| 4 | SECRET_KEY por defecto de desarrollo | Media (producción) |
| 5 | Tokens en localStorage | Media |

## 3. Plan de trabajo por fase (NEXUS-005)

| Fase | Contenido | Estado |
|------|-----------|--------|
| A | Inteligencia de Mercado (nichos, tendencias, fuentes, competencia, oportunidades) | PENDIENTE |
| B | Product Discovery y Afiliados (redes, comerciantes, productos, clasificaciones, comisiones) | PENDIENTE |
| C | Ofertas y Motor de Ventas (ofertas, propuestas, campañas, clics, conversiones verificadas) | PENDIENTE |
| D | Landing Pages y Embudos (landing pages, ofertas, formularios, leads, métricas) | PENDIENTE |
| E | Leads y Conversaciones (gestión de leads, contacto, consentimiento, historial, asignación, adaptador WhatsApp sin envío real) | PENDIENTE |
| F | Analítica Comercial (nichos, productos, ofertas, campañas, clics, leads, conversiones, comisiones, rendimiento) | PENDIENTE |
| G | Modelo Comercial Dual (circuito afiliados + circuito comercio directo, sin cobros reales) | PENDIENTE |
| H | Agentes y Automatización (integración con 3 agentes existentes, workflows comerciales, aprobaciones humanas) | PENDIENTE |
| I | API y Frontend (endpoints con contrato, validación, auth, autorización, aislamiento, persistencia, pruebas; conectar pantallas) | PENDIENTE |
| J | Seguridad y Calidad (pruebas unitarias/integración/HTTP, tsc -b, vite build) | PENDIENTE |
| K | Documentación (entregables en docs/ENTREGABLES/NEXUS-005/) | PENDIENTE |

## 4. Reglas aplicadas

- No reconstruir el proyecto desde cero.
- Conservar diseño, componentes y código existentes.
- No sobrescribir archivos sin inspeccionarlos.
- No eliminar datos.
- No modificar credenciales existentes.
- No exponer secretos.
- No usar servicios de pago ni créditos de pago.
- No depender de Codex.
- Priorizar implementaciones locales, gratuitas y verificables.
- No declarar una integración activa sin evidencia.
- Documentar cada fase y conservar checkpoints.

## 5. Criterios de aceptación

- Investigación comercial persistente.
- Productos evaluables.
- Ofertas persistentes.
- Campañas y landing pages.
- Captura de leads.
- Seguimiento de conversiones verificables.
- Analítica con datos trazables.
- Agentes integrados con el motor comercial.
- Workflows ejecutables.
- Aprobaciones humanas.
- API protegida.
- Frontend conectado a datos reales donde el módulo esté implementado.
- Pruebas automatizadas.
- Documentación coherente con el código.

## 6. Estados permitidos

APROBADO, APROBADO_CON_RESTRICCIONES, BLOQUEADO, RECHAZADO.

## 7. Próximo paso inmediato

Ejecutar Fase A — Inteligencia de Mercado: modelos, servicio, router, pruebas HTTP y documentación.

---
Estado de NEXUS-005 al iniciar: EN EJECUCIÓN.
