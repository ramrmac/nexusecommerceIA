# CAMBIOS IMPLEMENTADOS — NEXUS-UI-001

**Estado:** aplicados y validados.  
**Regla de oro cumplida:** no se reconstruyó el proyecto, no se reemplazó React por HTML estático, no se copió el HTML de referencia, no se eliminaron rutas ni componentes, no se modificó el backend, no se añadieron dependencias de pago ni externas innecesarias.

## 1. NUEVA DEPENDENCIA (única, requerida)

| Archivo | Cambio | Motivo |
|---------|--------|--------|
| `package.json` / `package-lock.json` | `+ @tailwindcss/vite@^4.3.5` (devDependency) | Tailwind v4 requiere este plugin para procesar `@import "tailwindcss"`, `@theme` y `@apply` en Vite. Sin él, la app queda sin estilos. |

## 2. CONFIGURACIÓN DE BUILD

| Archivo | Cambio |
|---------|--------|
| `vite.config.ts` | Se añade `tailwindcss()` a `plugins: [react(), tailwindcss()]`. Proxy y puerto de dev sin cambios. |

## 3. ENTRADA DE LA APLICACIÓN

| Archivo | Cambio |
|---------|--------|
| `index.html` | Se eliminan los enlaces externos a Google Fonts y Material Symbols Outlined (preconnects + hoja de estilos). Recurso externo retirado; funcionamiento local sin red. Meta, favicon, título y punto de entrada `/src/main.tsx` sin cambios. |

## 4. COMPONENTE DE ICONOS (nuevo)

| Archivo | Cambio |
|---------|--------|
| `src/components/ui/Icon.tsx` (nuevo) | Componente `Icon({ name, size?, ...props })` que mapea nombres de icono (convención Material Symbols usados en datos y navegación) a componentes de `lucide-react`. 47 nombres mapeados y verificados contra las exportaciones reales de `lucide-react` v1.91.0. Nombres desconocidos renderizan `MoreHorizontal` en lugar de texto plano. Se exporta desde `src/components/ui/index.ts`. |

## 5. REPARACIÓN DE ICONOS (texto → SVG)

Todos los spans que imprimían el nombre del icono como texto (`lucide-icon`, `material-symbols-outlined`) se reemplazan por `<Icon name={…} />`:

| Archivo | Qué cambió |
|---------|------------|
| `src/layouts/MainLayout.tsx` | Sidebar (ítems de menú), botón menú mobile, búsqueda global, notificaciones, perfil, modal de búsqueda global, acciones rápidas, tarjetas de acceso rápido. |
| `src/pages/Dashboard.tsx` | Selector de rango, botones Exportar/Actualizar, insignia de origen de datos, títulos de secciones (Nexus AI Insights, Automatizaciones, Actividad reciente, Estado de integraciones), iconos de actividad e integraciones en tablas. |
| `src/components/ui/KpiCard.tsx` | Icono de la métrica y icono de tendencia. |
| `src/components/ui/InsightCard.tsx` | Icono de categoría y icono de acción del botón. |
| `src/components/ui/States.tsx` | Empty state, error state y botones de acción (add/refresh). |
| `src/components/ui/DataTable.tsx` | Estados vacío/error, indicador de ordenación de columnas, paginación (anterior/siguiente). |
| `src/App.tsx` | Icono de "En construcción" de las páginas placeholder. |

Resultado: 0 ocurrencias de nombres de icono como texto visible; todos los iconos son SVG de `lucide-react`.

## 6. SISTEMA DE ESTILOS (`src/index.css`)

- Se elimina el bloque CSS de `material-symbols-outlined` (fuente retirada).
- `@layer components` reescrito en CSS plano sobre las variables del tema (`var(--color-*)`, `var(--radius-*)`, `var(--spacing-*)`) para capas de superficie, tarjetas, botones, badges, inputs, tablas, esqueletos y estados vacío/error. Esto evita que Tailwind v4 rechace `@apply` sobre clases de componente o propiedades personalizadas (`shadow-elevation-*`, `duration-state-change`, `ease-out-cubic`).
- Se añaden clases utilitarias simples para tokens no utilitarios: `.shadow-elevation-1/2/3`, `.duration-state-change`, `.ease-out-cubic`.
- Los tokens de diseño (colores oscuros, tipografía, espaciado, radios, sombras) se mantienen iguales que antes; coinciden con la identidad visual de referencia (superficie `#0F131B`, primario violeta, secundario cian).

## 7. AJUSTES MENORES DE COMPATIBILIDAD

| Archivo | Cambio |
|---------|--------|
| `src/pages/Dashboard.tsx` | Se elimina la clase inexistente `text-badge-warning` (el badge ya aplica su color). |
| `src/components/ui/InsightCard.tsx` | `text-label-xs` → `text-label-sm` (clase no definida en el tema). |
| `src/layouts/MainLayout.tsx` | Se añade la clase `.ease-out-cubic` al sidebar (transición definida en CSS). |

## 8. ARCHIVOS MODIFICADOS (resumen)

1. `package.json` — nueva devDependency `@tailwindcss/vite`
2. `package-lock.json` — bloqueo actualizado
3. `vite.config.ts` — plugin de Tailwind v4
4. `index.html` — recursos de fuente externos retirados
5. `src/index.css` — componentes de capa visual en CSS plano sobre tokens
6. `src/components/ui/Icon.tsx` — **nuevo**
7. `src/components/ui/index.ts` — exporta `Icon`
8. `src/components/ui/Button.tsx` — sin cambios (usa Icon vía consumers)
9. `src/components/ui/KpiCard.tsx` — iconos reales
10. `src/components/ui/InsightCard.tsx` — iconos reales + clase de texto
11. `src/components/ui/States.tsx` — iconos reales
12. `src/components/ui/DataTable.tsx` — iconos reales
13. `src/layouts/MainLayout.tsx` — iconos reales + transición sidebar
14. `src/pages/Dashboard.tsx` — iconos reales + clases de texto
15. `src/App.tsx` — icono real en placeholder

**No se tocó:** backend, rutas, `App.tsx` rutas (salvo icono), páginas placeholder, flujos de autenticación/pagos/CoDi/Payment Links/webhooks, `mockData.ts`, servicios de API, gráficos de recharts, `.env`.
