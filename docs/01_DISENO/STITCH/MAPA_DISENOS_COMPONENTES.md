# MAPA DE DISEÑOS DE COMPONENTES - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2026-12-15  
**Estado:** ✅ DISEÑOS NO DISPONIBLES - MAPA PENDIENTE DE DISEÑO  
**Directorio:** `docs/01_DISENO/STITCH/`

## Propósito

Este documento mapea los componentes de interfaz de usuario que deberían tener referencia visual en Google Stitch, basándose en la implementación actual del frontend y el design system del proyecto.

## Estructura de Componentes del Frontend

### Componentes UI Principales (src/components/ui/)

| Componente | Archivo | Descripción | Referencia Stitch |
|------------|---------|-------------|-------------------|
| Button | `Button.tsx` | Botones primarios, secundarios, peligrosos | ❌ Pendiente |
| KpiCard | `KpiCard.tsx` | Cards de KPIs dashboard | ❌ Pendiente |
| InsightCard | `InsightCard.tsx` | Cards con insights y acciones | ❌ Pendiente |
| DataTable | `DataTable.tsx` | Tablas con sorting, filtering | ❌ Pendiente |
| DetailDrawer | `DetailDrawer.tsx` | Drawer para detalle de ítems | ❌ Pendiente |
| ConfirmModal | `ConfirmModal.tsx` | Modales de confirmación | ❌ Pendiente |
| StatusBadge | `StatusBadge.tsx` | Badges de estado | ❌ Pendiente |
| InsightCard | `InsightCard.tsx` | Cards con información relevante | ❌ Pendiente |

### Layouts Principales

| Layout | Archivo | Descripción | Referencia Stitch |
|--------|---------|-------------|-------------------|
| MainLayout | `src/layouts/MainLayout.tsx` | Layout principal con sidebar, header | ❌ Pendiente |
| Page Layout | Varios pages | Layouts por página | ❌ Pendiente |

### Páginas / Pantallas

| Pantalla | Enrutador | Componentes Principales | Referencia Stitch |
|----------|-----------|------------------------|-------------------|
| Dashboard | `/` | KpiCard, InsightCard, DataTable | ❌ Pendiente |
| Market Intelligence | `/market-intelligence` | DataTable, InsightCard, gráficas | ❌ Pendiente |
| Products | `/products` | DataTable, filtros, comparación | ❌ Pendiente |
| Products Details | `/products/:id` | Ficha de producto, especificaciones | ❌ Pendiente |
| Sales Pipeline | `/sales-pipeline` | Tabla de oportunidades | ❌ Pendiente |
| Conversations | `/conversations` | Lista de conversaciones, chat | ❌ Pendiente |

### Componentes de Formularios

| Componente | Archivo | Descripción | Referencia Stitch |
|------------|---------|-------------|-------------------|
| Form inputs | Varios | Inputs, selects, textareas | ❌ Pendiente |
| Validación | `src/hooks/` | Hooks de validación | ❌ Pendiente |
| Estados de formulario | `src/hooks/use-form` | loading, success, error | ❌ Pendiente |

### Componentes de Gráficas

| Componente | Librería | Descripción | Referencia Stitch |
|------------|----------|-------------|-------------------|
| Recharts charts | `Recharts 3.11.3` | LineChart, PieChart, ComposedChart | ❌ Pendiente |
| Dashboard KPIs | Custom | KPIs con trend indicators | ❌ Pendiente |

### Modales y Dialogs

| Componente | Archivo | Descripción | Referencia Stitch |
|------------|---------|-------------|-------------------|
| ConfirmModal | `ConfirmModal.tsx` | Modales de confirmación | ❌ Pendiente |
| DetailDrawer | `DetailDrawer.tsx` | Drawer para detalle | ❌ Pendiente |

## Estado Actual de Implementación

### Componentes Implementados (100%)
- Botones básicos con Tailwind CSS
- Cards básicas de KPIs
- Tablas con datos mock
- Navegación responsive
- Estados de loading/error

### Componentes Pendientes de Validación Visual
- **Todas las referencias Stitch** - No disponibles en repositorio
- **Variantes de componentes** - Definidas en código pero sin referencia visual
- **Interacciones específicas** - Animations, hover states sin validación Stitch
- **Responsive detallado** - Breakpoints y comportamientos sin referencia visual

## Componentes Reutilizables Identificados

1. **Button** - Usado en múltiples pantallas, consistente en Tailwind
2. **KpiCard** - Patrón repetido en Dashboard
3. **DataTable** - Tabla reusable con sorting/filtering
4. **MainLayout** - Sidebar + header pattern
5. **InsightCard** - Cards con acción asociada

## Inconsistencias Detectadas (vs Design System Ideal)

1. **Sin referencia visual Stitch** - Todos los componentes carecen de validación contra diseños oficiales
2. **Consistencia de variantes** - Algunos componentes tienen variantes limitadas
3. **Estados de interacción** - Hover, focus, active states sin documentación visual
4. **Espaciado sistemático** - Usando Tailwind defaults vs. sistema de espaciado definido

## Próximos Pasos

1. **Solicitar diseños de Google Stitch** al equipo de diseño
2. **Validar cada componente** contra los diseños cuando lleguen
3. **Actualizar MAPA_DISENOS_COMPONENTES.md** con referencias visuales
4. **Crear DECISIONES_VISUALES.md** documentando decisiones tomadas
5. **Mantener consistency** en la implementación actual mientras se solicitan diseños

## Documentación Relacionada

- `INVENTARIO_DISENOS.md` - Inventario completo de diseños
- `COMPARATIVA_FRONTEND.md` - Comparación frontend vs Stitch (pending)
- `DECISIONES_VISUALES.md` - Decisiones visuales canónicas (pending)

---

**Estado:** Mapa creado pero pendiente de validación con diseños Stitch reales.  
**Fecha de creación:** 2026-12-15  
**Próxima actualización:** Cuando arriben los diseños de Google Stitch