# CAUSAS DE LOS PROBLEMAS VISUALES — NEXUS-UI-001

## Causa 1 — Tailwind v4 no integrado en Vite (interfaz sin estilos)

**Archivo:** `vite.config.ts`  
**Evidencia:** `plugins: [react()]` solo; `@tailwindcss/vite` no estaba instalado ni registrado.  
**Consecuencia:** `@import "tailwindcss"`, el bloque `@theme` y todas las directivas `@apply` de `src/index.css` eran inoperantes. Ninguna clase de utilidad del design system (`bg-surface`, `text-on-surface`, `p-gutter-lg`, `flex`, `border-outline-variant`, …) se generaba, por lo que la app se renderizaba con estilos por defecto del navegador.  
**Corrección:** `npm install -D @tailwindcss/vite@4.3.5` y registro del plugin en `vite.config.ts` junto a `react()`.  
**Validación:** `npx vite build` termina sin errores de CSS.

## Causa 2 — Iconos renderizados como texto plano

**Archivos:** `src/layouts/MainLayout.tsx`, `src/pages/Dashboard.tsx`, `src/components/ui/KpiCard.tsx`, `src/components/ui/InsightCard.tsx`, `src/components/ui/States.tsx`, `src/components/ui/DataTable.tsx`, `src/App.tsx`  
**Evidencia:** patrones como `<span className="lucide-icon">{item.icon}</span>` y `<span className="material-symbols-outlined">dashboard</span>`. El contenido del span es el nombre del icono (`dashboard`, `insights`, …), que el navegador imprime como texto literal.  
**Consecuencia:** se leían nombres de icono en lugar de símbolos; la navegación parecía "concatenada" y sin iconos.  
**Corrección:** nuevo componente `src/components/ui/Icon.tsx` que mapea el nombre (convención Material Symbols) al componente de `lucide-react` equivalente (72 referencias verificadas contra las exportaciones de `lucide-react` v1.91.0). Nombres sin mapeo renderizan `MoreHorizontal` en lugar de texto plano. Se reemplazaron todos los `span` de icono por `<Icon name={…} />`. Se eliminó el enlace externo a Material Symbols Outlined de `index.html`.

## Causa 3 — Recursos de fuente externos (dependencia de red)

**Archivo:** `index.html` (antes)  
**Evidencia:** `<link rel="stylesheet" href="https://fonts.googleapis.com/…Material+Symbols+Outlined…">` y preconnects a Google Fonts.  
**Consecuencia:** sin conexión a internet los iconos de Material Symbols no cargan; el funcionamiento local dependía de un servicio externo (regla 9 del encargo).  
**Corrección:** se eliminaron los enlaces a Google Fonts y Material Symbols de `index.html`. Las pilas de fuentes de `index.css` mantienen `sans-serif` como fallback. Los iconos usan `lucide-react` (SVG local, sin red).

## Causa 4 — Composición de clases incompatible con Tailwind v4 (errores de build)

**Archivo:** `src/index.css`  
**Evidencia:** `@apply surface-base` (clase de componente, no utilidad) y `@apply` de propiedades personalizadas (`duration-state-change`, `shadow-elevation-1`) provocaban `Cannot apply unknown utility class` en el build de Tailwind v4.  
**Corrección:** reescritura de `@layer components` en CSS plano usando las variables del tema (`var(--color-*)`, `var(--shadow-elevation-*)`, etc.) y clases utilitarias simples para los tokens que no son utilidades de Tailwind (`.shadow-elevation-1/2/3`, `.duration-state-change`, `.ease-out-cubic`).  
**Validación:** build de producción limpio.

## Causa 5 (menor) — Clases de utilidad inexistentes

**Evidencia:** `text-badge-warning` (Dashboard) y `text-label-xs` (InsightCard) no están definidas en el tema.  
**Corrección:** `text-badge-warning` eliminado (el badge ya trae su color); `text-label-xs` cambiado a `text-label-sm`.

## Problemas descartados como causas

- No se eliminaron rutas, páginas ni componentes (ninguna ruta tocada).
- No se sustituyeron integraciones reales por mocks (el dashboard ya usaba `mockData` con bandera `isDemo`; se conserva).
- No se modificó el backend, autenticación, CoDi Push, Payment Links ni webhooks.
- No se añadieron dependencias de pago ni externas excepto `@tailwindcss/vite` (requerido por Tailwind v4, ya presente en el ecosistema del proyecto).
