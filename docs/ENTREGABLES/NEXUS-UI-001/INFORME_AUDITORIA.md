# INFORME DE AUDITORÍA — NEXUS-UI-001

**Fecha:** 2026-12-15  
**Responsable:** PI + NVIDIA Nemotron 3 Ultra 550B-A55B  
**Alcance:** Frontend React de Nexus Affiliate Commerce AI (no se toca el backend)

## 1. PUNTO DE ENTRADA Y ARQUITECTURA

- Entrada: `index.html` → `src/main.tsx` → `src/App.tsx` (React 19, Vite 8).
- Ruteo: `react-router-dom` v7, `BrowserRouter`, `Routes` con `MainLayout` como layout padre (`Outlet`).
- Páginas implementadas: `/dashboard` (Dashboard), `/market-intelligence` (MarketIntelligence), `/products` (Products).
- Resto de rutas: páginas `PlaceholderPage` ("En desarrollo") — no se simulan funcionalidades inexistentes.
- Rutas de pagos/CoDi/Payment Links/webhooks existen como placeholders: `/payments`, `/payments/transactions`, `/payments/webhooks`, `/payments/reconciliation`. No se modificaron flujos de autenticación, pagos ni webhooks.
- Estado de datos: modo demo con `mockData.ts` (`getMockDashboardSummary` etc.), claramente identificado como datos simulados. Backend no modificado.

## 2. FRAMEWORK, ESTILOS E ICONOS

| Capa | Detalle |
|------|---------|
| Framework | React 19 + Vite 8 |
| Estilos | `src/index.css`: `@import "tailwindcss"` + `@theme` (Tailwind CSS v4) con design system oscuro (tokens `--color-*`, `--font-*`, `--spacing-gutter-*`, `--radius-*`, `--shadow-elevation-*`) |
| Config Tailwind | No existe `tailwind.config.js`; Tailwind v4 requiere el plugin `@tailwindcss/vite` en `vite.config.ts` |
| Iconos | `lucide-react` v1.91.0 instalado en `package.json` |
| Fuente | `index.html` referencia Google Fonts (Afacad Flux, Instrument Sans, Source Code Pro) y Material Symbols Outlined (recursos externos) |
| Otros UI | `clsx`, `tailwind-merge`, `recharts` (gráficos), `zustand` (estado) |

## 3. PROBLEMAS VISUALES IDENTIFICADOS

### P1 — Interfaz prácticamente sin estilos
**Síntoma:** botones, tarjetas, inputs, tablas y navegación se ven con estilos por defecto del navegador.  
**Causa raíz:** `vite.config.ts` solo registraba el plugin `react()`. Tailwind v4 no estaba integrado, por lo que `@import "tailwindcss"`, el bloque `@theme` y todas las directivas `@apply` de `src/index.css` eran inoperantes. Las clases de utilidad (`flex`, `p-gutter-lg`, `text-on-surface`, `bg-surface`, …) nunca se generaban.

### P2 — Iconos como nombres de texto visible
**Síntoma:** se leen literalmente `dashboard`, `insights`, `shopping_cart`, `notifications`, `person_add`, `chat`, `account_balance`, `settings`, `smart_toy`, `bolt`, `schedule`, etc.  
**Causa raíz:** los iconos se renderizaban como `<span className="lucide-icon">{item.icon}</span>` (y antes `material-symbols-outlined`), es decir, el nombre del icono como texto plano dentro de un span. `lucide-react` está instalado pero ninguno de sus componentes se estaba instanciando. La fuente Material Symbols Outlined se carga de Google Fonts (recurso externo), con lo que incluso si la clase fuera correcta, el render dependería de la red.

### P3 — Navegación comprimida y elementos concatenados
**Síntoma:** sidebar y header sin jerarquía visual clara; ítems de menú sin iconos reconocibles (se ve el texto del nombre).  
**Causa:** consecuencia de P1 (sin estilos, los `gap`, `px`, `border`, colores de superficie no aplican) y P2.

### P4 — Datos del dashboard sin presentación apropiada
**Síntoma:** KPIs, tablas de campañas, productos afiliados, automatizaciones, actividad e integraciones se renderizan pero sin superficie, sombreado, badges de estado ni espaciado consistente.  
**Causa:** P1; además clases inexistentes o mal referenciadas (`text-badge-warning`, `text-label-xs`) y composición de clases con `@apply` de clases de componente que Tailwind v4 rechaza en tiempo de build.

## 4. EVALUACIÓN RÁPIDA DEL HTML DE REFERENCIA

Vista en `docs/01_DISENO/dashboard_principal_nexus_affiliate_commerce_ai.html` (65 KB). Se usa solo como referencia estética; no se copia su código.

- Paleta oscura (`#0F131B` superficie, primas violeta/cian): **reutilizable como idea** — `src/index.css` ya define tokens equivalentes (`--color-surface`, `--color-primary`, `--color-secondary`).
- Sidebar con logo "NEXUS", secciones y estados activos: **adaptable** — `MainLayout` ya tiene esta estructura; se conserva.
- Tarjetas de métricas y badges de estado: **adaptable** — existen `KpiCard`, `InsightCard`, `StatusBadge`.
- Gráficos (recharts) y tablas: **adaptable** — existen `DataTable` y `components/charts`.
- Tipografía vía Google Fonts: **SOLO_REFERENCIA** (recurso externo; la pila de fuentes tiene fallback `sans-serif`).
- Iconografía Material Symbols Outlined (CDN): **DESCARTADO** — se reemplaza por `lucide-react` (dependencia ya instalada, local, sin red).
- Código HTML/JS del archivo de referencia: **DESCARTADO** — no se copia; se reimplementa en los componentes React existentes.

## 5. CONCLUSIONES DE AUDITORÍA

Los problemas no son exclusivamente CSS: son (a) falta de integración de Tailwind v4 en Vite, (b) iconos renderizados como texto plano, y (c) dependencia de fuentes externas. El frontend React, las rutas, los datos mock y la arquitectura se conservan intactos.
