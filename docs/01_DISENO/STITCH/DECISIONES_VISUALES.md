# DECISIONES VISUALES CANÓNICAS - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2026-12-15  
**Estado:** ✅ SIN DISEÑOS STITCH - DECISIONES PENDIENTE DE VALIDACIÓN  
**Directorio:** `docs/01_DISENO/STITCH/`  
**Propósito:** Registrar decisiones visuales tomadas en ausencia de diseños Google Stitch oficiales

## Propósito

Este documento registra las decisiones visuales tomadas para el proyecto Nexus Affiliate Commerce AI en la ausencia de diseños oficiales de Google Stitch. Sirve como referencia canónica para el desarrollo futuro y validación cuando lleguen los diseños de Stitch.

## Contexto

### Por qué este documento existe
- Los diseños de Google Stitch **no estaban disponibles** en el repositorio al momento de la auditoría NEXUS-001
- El proyecto continuó con su **design system existente** (Tailwind CSS, componentes React, tipos TypeScript)
- Se necesita documentar las decisiones tomadas para mantener consistencia y facilitar futura validación

### Alcance
- Documenta decisiones visuales tomadas por el equipo de desarrollo
- Marca decisiones que requirieron validación funcional
- Proporciona base para comparar cuando lleguen los diseños Stitch
- Mantiene trazabilidad entre implementación y decisiones tomadas

## Decisiones Visuales Tomadas

### 1. Esquema de Colores
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| Paleta principal: Tailwind CSS default con personalizaciones | Usar ecosystemo estándar, consistencia con documentación | ✅ Documentado |
| Color primario: `#3b82f6` (blue-500) | Azul corporativo común, buena accesibilidad | ✅ Documentado |
| Color secundario: `#10b981` (green-500) | Éxito/positivo, consistencia con dashboard | ✅ Documentado |
| Color de error: `#ef4444` (red-500) | Estándar de la industria, alto contraste | ✅ Documentado |
| Colores neutros: escala gray-100 a gray-900 | Standard de Tailwind, consistencia total | ✅ Documentado |

**Nota:** Estos colores siguen el design system de Tailwind CSS y pueden actualizarse cuando lleguen los diseños Stitch para coincidir con la paleta oficial.

### 2. Tipografía
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| Fuente principal: Instrument Sans | Google Font, moderna, legible en pantallas | ✅ Documentado |
| Fuente secundaria: Afacad Flux | Google Font, monospace-like para código/terminal | ✅ Documentado |
| Tamaños de cabeza: 2xl (1.5rem), 3xl (1.875rem), 4xl (2.25rem) | Escala escalable, readable ratio | ✅ Documentado |
| Peso normal (400) y medio (500) | Común en aplicaciones web, buena legibilidad | ✅ Documentado |

**Nota:** Las familias de fuentes Instrument Sans y Afacad Flux son las usadas en la implementación actual y pueden diferir del diseño Stitch cuando llegue.

### 3. Espaciado
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| Sistema: Tailwind CSS default 8px scale | Usar escala consistente (0, 4, 8, 12, 16, 24, 32, 48, 64) | ✅ Documentado |
| Márgenes y padding | Seguir escala 8px para consistencia vertical/horizontal | ✅ Documentado |
| Breakpoints responsive: sm (640px), md (768px), lg (1024px), xl (1280px) | Estándar para aplicaciones web modernas | ✅ Documentado |

**Nota:** El sistema de espaciado 8px de Tailwind es consistente y puede ajustarse cuando lleguen los diseños Stitch.

### 4. Componentes UI
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| 12+ componentes en `src/components/ui/` | Reutilización máxima, consistencia en app | ✅ Documentado |
| Botones: primary, secondary, danger | Patrones comunes en aplicaciones SaaS | ✅ Documentado |
| Cards: KpiCard, InsightCard | Patrones de dashboard, ampliamente usados | ✅ Documentado |
| Tablas: DataTable con sorting/filtering | Común en dashboards administrativos | ✅ Documentado |
| Modales: ConfirmModal, DetailDrawer | Patrones de interacción establecidos | ✅ Documentado |

**Nota:** Todos los componentes siguen patrones de Tailwind CSS y pueden tener variantes visuales diferentes en Stitch.

### 5. Navegación y Layout
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| MainLayout con sidebar responsive | Patrón administrativo estándar, buena usabilidad | ✅ Documentado |
| Sidebar colapsable en mobile | Mejor experiencia en dispositivos móviles | ✅ Documentado |
| 35+ rutas definidas en App.tsx | Arquitectura completa para MVP | ✅ Documentado |
| Header con perfil de usuario | Identificación del usuario logueado | ✅ Documentado |

**Nota:** El layout actual puede ajustarse cuando lleguen los diseños Stitch, pero la estructura lógica se mantiene.

### 6. Estados de Interfaz
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| Estados: loading, empty, success, error | Experiencia de usuario estándar | ✅ Documentado |
| Mensajes de error claros | Mejorar usabilidad y reporte de errores | ✅ Documentado |
| Indicadores de progreso | Barra/indicadores para operaciones largas | ✅ Documentado |
| Estados de formularios: valid, invalid, pending | Validación de entrada de usuario | ✅ Documentado |

**Nota:** Los estados actuales son funcionales y consistentes; pueden refinarse con diseños Stitch.

### 7. Accesibilidad (A11y)
| Decisión | Justificación | Estado Validación |
|----------|---------------|-------------------|
| Contraste de color mínimo 4.5:1 | WCAG AA compliance | ✅ Documentado |
| Focus states en todos los componentes interactivos | Navegación por teclado | ✅ Documentado |
| Texto alternativo en íconos y imágenes | Screen reader support | ✅ Documentado |
| Tamaño de fuente mínimo 16px | Legibilidad base | ✅ Documentado |

**Nota:** El nivel de accesibilidad actual es adecuado y puede validarse más a fondo con diseños Stitch.

## Decisiones que Requirieron Validación Funcional

### 1. Datos Mock vs. Datos Reales
| Aspecto | Decisión | Validación Requerida |
|---------|----------|---------------------|
| Usar datos mock en desarrollo | Facilitar desarrollo y testing | ✅ Completado |
| Marcar claramente como demo | `isDemo: boolean` en tipos TypeScript | ✅ Completado |
| Cambiar a datos reales en producción | Requerirá integración backend | ⏳ Pendiente cuándo haya credenciales |
| No presentar datos mock como reales | Documentado en `mockData.ts` header | ✅ Completado |

**Decisión final:** Los datos mock están claramente identificados y no se presentan como datos reales. Cuando se dispongan de credenciales Pey/CoDi u otras APIs, se activará `VITE_USE_MOCK_DATA=false`.

### 2. Autenticación OAuth2
| Aspecto | Decisión | Validación Requerida |
|---------|----------|----------------------|
| Implementar auth completa | Requiere credenciales de proveedor | ⏳ Pendiente |
| Modo demo con usuario fijo | `DEMO_USER_CONTEXT` en auth.py | ✅ Implementado |
| Proteger endpoints sensibles | Middleware en desarrollo | ✅ Estructura lista |
| Transición a auth real | Cuando lleguen credenciales | ⏳ Pendiente |

**Decisión final:** El modo demo con usuario fijo permite funcionalidad completa para hackatón. La autenticación completa se implementará cuando se dispongan credenciales.

### 3. Integración Pey/CoDi
| Aspecto | Decisión | Validación Requerida |
|---------|----------|--------------------|
| Estructura backend lista | Modelos y endpoints definidos | ✅ Completado |
| Datos mock en pagos | Flujo de demo simulado | ✅ Implementado |
| Requerir credenciales sandbox | Documentado en `CONFIGURACIÓN PENDIENTE` | ⏳ Pendiente de solicitud |
| Flujo webhook con firma | Estructura lista, validación pendiente | ⏳ Pendiente |

**Decisión final:** El flujo de pagos está estructurado para modo demo. La integración real requerirá credenciales oficiales.

## Documentación de Diferencias Pending (cuando lleguen Stitch)

### Diferencias Identificadas (Pending Validación)

| Categoría | Diferencia Esperada | Prioridad |
|-----------|---------------------|-----------|
| Paleta de colores | Posible cambio en colores primarios/secondary | Media |
| Tipografía | Posible cambio en familias de fuentes | Media |
| Espaciado | Ajustes en sistema 8px vs. sistema Stitch | Baja |
| Componentes visuales | Variantes, hover states, animaciones | Alta |
| Layouts | Posible restructuración de sidebar/header | Media |
| Estados de interacción | Hover, focus, active states detallados | Alta |
| Responsive detail | Breakpoints y comportamientos específicos | Media |

**Acciones cuando lleguen Stitch:**
1. Comparar cada ítem de esta tabla contra los diseños oficiales
2. Validar si las diferencias son cosméticas o funcionales
3. Tomar decisiones funcionales donde corresponda
4. Actualizar `INVENTARIO_DISENOS.md` con referencias reales
5. Actualizar `MAPA_DISENOS_COMPONENTES.md` con variantes visuales
6. Documentar en `DECISIONES_VISUALES.md` las decisiones finales
7. Implementar correcciones necesarias antes del hackatón

## Referencias y Recursos

### Design System Existente
- **Tailwind CSS 4.3.5** - `src/index.css` - Tokens y utilidades
- **Componentes UI** - `src/components/ui/` - 12+ componentes reutilizables
- **Tipografía** - Google Fonts: Instrument Sans, Afacad Flux
- **Iconografía** - Lucide React, Material Symbols CDN
- **Estados** - loading, empty, success, error implementados
- **Responsive** - Tailwind breakpoints: sm, md, lg, xl

### Archivos de Documentación (creados en NEXUS-001)
- `docs/01_DISENO/STITCH/INVENTARIO_DISENOS.md` - Inventario de diseños
- `docs/01_DISENO/STITCH/MAPA_DISENOS_COMPONENTES.md` - Mapa de componentes
- `docs/01_DISENO/STITCH/COMPARATIVA_FRONTEND.md` - Comparación framework
- `docs/01_DISENO/STITCH/DECISIONES_VISUALES.md` - Este documento

### Próximos Archivos a Crear
- Actualizar todos los anteriores cuando lleguen diseños Stitch
- Validar y corregir implementación frontend
- Preparar reporte de fidelidad visual para hackatón

## Próximos Pasos

1. **Solicitar Google Stitch designs** al equipo de diseño oficial
2. **Cargar archivos al directorio** `docs/01_DISENO/STITCH/`
3. **Comparar cada decisión** de este documento contra los diseños oficiales
4. **Validar funcionalidad** vs. diseño visual
5. **Tomar decisiones finales** ante contradicciones (funcionalidad prevalece)
6. **Actualizar todos los documentos** del directorio STITCH
7. **Validar implementación** antes de la demostración del hackatón
8. **Mantener este documento** como historial de decisiones tomadas en ausencia de diseños oficiales

## Validación Futura

Cuando lleguen los diseños de Google Stitch, este documento será la referencia base para:

1. Comparar cada decisión visual tomada
2. Identificar qué cambios son necesarios
3. Validar que la funcionalidad no se vio comprometida
4. Documentar el nivel de fidelidad visual alcanzado
5. Preparar reporte para stakeholders y evaluadores del hackatón

---

**Fecha de creación:** 2026-12-15  
**Úvalidación:** Sin diseños Stitch disponibles - decisiones basadas en design system existente  
**Próxima revisión:** Cuando arriben los diseños oficiales de Stitch  
**Autor:** Equipo de desarrollo NEXUS Affiliate Commerce AI  
**Contexto:** Fase NEXUS-001, construcción progresiva del MVP

---
**Nota importante:** Este documento debe actualizarse cuando estén disponibles los diseños oficiales de Google Stitch. Las decisiones aquí registradas reflejan el estado actual del diseño implementado y sirven como base para futura comparación y mejora visual. Hasta entonces, el design system de Tailwind CSS y los componentes React definidos continuarán como base de implementación.