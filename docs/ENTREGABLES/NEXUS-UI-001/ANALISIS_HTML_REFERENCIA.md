# ANÁLISIS DEL HTML DE REFERENCIA — NEXUS-UI-001

**Archivo:** `docs/01_DISENO/dashboard_principal_nexus_affiliate_commerce_ai.html` (65 KB)  
**Uso:** referencia estética únicamente. No es la aplicación principal ni se convierte en frontend de producción. No se copia su código.

## 1. ELEMENTOS EVALUADOS

| Elemento | Clasificación | Motivo / destino |
|----------|---------------|------------------|
| Paleta oscura: superficie `#0F131B`, primario violeta, secundario cian, estado success/warning/error | **REUTILIZABLE (idea)** | Los tokens de `src/index.css` ya definen equivalentes (`--color-surface`, `--color-primary`, `--color-secondary`, `--color-success/…`). Se conservan los tokens existentes; no se importa CSS del archivo. |
| Identidad visual SaaS oscura, profesional | **REUTILIZABLE (idea)** | Guía el ajuste de componentes existentes; no se copia código. |
| Sidebar con logo "NEXUS", nombre, secciones y subsecciones, estados activos | **ADAPTABLE** | `src/layouts/MainLayout.tsx` ya tiene esta estructura; se repara (iconos reales, espaciado, mobile) sin reescribirla. |
| Header fijo con búsqueda, notificaciones, perfil de usuario | **ADAPTABLE** | Ya existe en `MainLayout`; se conserva y se estiliza con los tokens actuales. |
| Tarjetas de métricas (KPI) con fuente, cambio % y badge de demo | **ADAPTABLE** | Existe `src/components/ui/KpiCard.tsx`; se mantiene y se arreglan sus iconos. |
| Tarjetas de insight (Nexus AI Insights) | **ADAPTABLE** | Existe `InsightCard.tsx`; se mantiene. |
| Tablas de campañas, productos, automatizaciones, actividad, integraciones | **ADAPTABLE** | Existe `DataTable.tsx`; se mantiene. |
| Gráficos de rendimiento | **ADAPTABLE** | Existe `components/charts` con `recharts`; no se toca (errores TS preexistentes, no relacionados). |
| Tipografía (Afacad Flux, Instrument Sans, Source Code Pro vía Google Fonts) | **SOLO_REFERENCIA** | Recurso externo de red; no se garante localmente. La pila de fuentes de `index.css` tiene fallback `sans-serif`. No se añaden enlaces externos. |
| Iconografía Material Symbols Outlined (CDN de Google Fonts) | **DESCARTADO** | Fuente externa; nombres de icono no renderizaban. Se reemplaza por `lucide-react` (ya en `package.json`, local, sin red). |
| Código HTML/JS/CSS del archivo de referencia | **DESCARTADO** | No se copia; es HTML estático ajeno a la arquitectura React. |

## 2. DECISIÓN

El HTML de referencia aporta valor solo como **inspiración visual** (paleta, distribución sidebar/header, tarjetas de métricas, badges de estado). Cero líneas de su HTML, CSS o scripts se reutilizan en el frontend de producción. Todo se reimplementa sobre los componentes React existentes.
