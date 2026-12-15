# COMPARATIVA FRONTEND vs GOOGLE STITCH DISEÑOS - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2026-12-15  
**Estado:** ✅ DISEÑOS NO DISPONIBLES - COMPARACIÓN PENDIENTE  
**Directorio:** `docs/01_DISENO/STITCH/`

## Propósito

Este documento documentaría la comparación entre la implementación actual del frontend y los diseños de Google Stitch. Dado que **no hay diseños de Stitch disponibles en el repositorio**, este documento establece el framework para cuándo estén disponibles y documenta el estado actual.

## Estado Actual de la Comparación

### Hallazgo Crítico
**No hay diseños de Google Stitch disponibles** para comparar con la implementación actual del frontend de Nexus Affiliate Commerce AI.

| Área | Implementación Actual | Diseño Stitch | Diferencia |
|------|----------------------|---------------|------------|
| Dashboard | ✅ Implementado con datos mock | 📋 Pendiente de carga | No comparable |
| Market Intelligence | ✅ Implementado con datos mock | 📋 Pendiente de carga | No comparable |
| Products | ✅ Implementado con datos mock | 📋 Pendiente de carga | No comparable |
| Layouts | ✅ MainLayout con sidebar | 📋 Pendiente de carga | No comparable |
| Componentes UI | ✅ 12+ componentes implementados | 📋 Pendiente de carga | No comparable |
| Navegación | ✅ 35+ rutas definidas | 📋 Pendiente de carga | No comparable |

## Framework para Comparación (cuando lleguen los diseños)

### Cuando Arriben los Diseños de Stitch

1. **Ejecutar comparación pantalla por pantalla**
   - Dashboard vs Diseño Stitch Dashboard
   - Market Intelligence vs Diseño Stitch Market
   - Products vs Diseño Stitch Products
   - ... y así sucesivamente

2. **Clasificar diferencias por cada pantalla**
   - COINCIDE: Elementos idénticos en posición, tamaño, comportamiento
   - COINCIDE_PARCIALMENTE: Algunos elementos coinciden, otros no
   - NO_IMPLEMENTADO: Pantalla o elemento inexistente en uno de los dos
   - IMPLEMENTADO_CON_DISEÑO_DIFERENTE: Distinta implementación pero misma finalidad
   - REQUIERE_DECISION_FUNCIONAL: contradicción entre diseño y requisito funcional

3. **Identificar componentes reutilizables**
   - Cuáles componentes ya existen y son reutilizables
   - Cuáles necesitan ser creados o modificados
   - Cuáles pueden reutilizarse con ajustes menores

4. **Documentar inconsistencias**
   - Componentes con implementación diferente a diseño
   - Variantes de diseño no implementadas
   - Estados de interacción faltantes
   - Comportamientos responsive diferent

## Estado Actual de Componentes (Sin Referencia Stitch)

### Dashboard
| Elemento | Implementación | Comentario |
|----------|---------------|------------|
| KPI Cards | 5 KPIs con datos mock | Estructura implementada |
| Insight Cards | 4 insights con acciones | Estructura implementada |
| DataTable | Tabla interactiva | Datos mock, estructura OK |
| Navegación | Sidebar + header | Responsive, implementado |
| Gráficas | Recharts LineChart/PieChart | Librería implementada |

### Market Intelligence
| Elemento | Implementación | Comentario |
|----------|---------------|------------|
| Nichos | Lista con filtros | Datos mock, estructura OK |
| Filtros | Drawer de filtros | Implementado |
| Detail Drawer | Detalle de nicho | Estructura definida |

### Products
| Elemento | Implementación | Comentario |
|----------|---------------|------------|
| Tabla de productos | Tabla con filtros | Datos mock, estructura OK |
| Comparación | Comparador de productos | Implementado |
| Ficha de producto | Drawer de detalle | Estructura definida |

## Reglas para Cuando Hay Diseños Stitch

### Prioridad de Validación

1. **Requisitos funcionales prevalecen** - Si un diseño contradice un requisito funcional o de seguridad, seDocumenta la diferencia y se prevalece el requisito funcional.

2. **No reconstruir innecesariamente** - Los componentes existentes que funcionan bien no deben reescribirse solo por similitud visual.

3. **No eliminar funcionalidades útiles** - La funcionalidad sobrepuja la similitud visual.

4. **No inventar interacciones** - Solo documentar interacciones definidas en Stitch.

5. **Mantener responsive** - Todo cambio debe mantener o mejorar el responsive actual.

6. **Conservar accesibilidad** - A11y no debe degradarse en nombre del diseño.

7. **Consistencia entre módulos** - Los patrones deben ser consistentes en toda la aplicación.

8. **Separar preocupaciones** - Presentación, lógica de negocio y datos deben permanecer separados.

9. **Respetar contratos de API** - Cualquier cambio visual no debe romper los contratos API existentes.

10. **No datos ficticios como reales** - Cualquier dato de demo debe estar claramente identificado.

## Documentación Generada (Placeholder)

### DECISIONES_VISUALES.md
*Este documento se creará cuando lleguen los diseños de Stitch y se realice la comparación.*

**Contenido esperado:**
- Decisiones visuales canónicas tomadas
- Referencias a diseños Stitch
- Diferencias identificadas y justificaciones
- Componentes que requieren actualización
- Hitos go/no-go para validación visual

### Cuándo Actualizar este Documento

1. Cuando los archivos de Google Stitch lleguen al repositorio
2. Después de comparar cada pantalla y componente
3. Después de tomar decisiones sobre discrepancias
4. Después de implementar correcciones necesarias
5. Antes de la demostración del hackatón (para validar fidelidad visual)

## Próximos Pasos

1. **Solicitar Google Stitch designs** al equipo de diseño
2. **Cargar archivos al directorio** `docs/01_DISENO/STITCH/`
3. **Ejecutar comparación pantalla por pantalla**
4. **Clasificar y documentar todas las diferencias**
5. **Tomar decisiones funcionales** ante contradicciones
6. **Actualizar DECISIONES_VISUALES.md**
7. **Implementar correcciones necesarias**
8. **Validar que el frontend funcione correctamente** después de cambios
9. **Preparar demostración** validando fidelidad visual

## Documentos Relacionados

- `INVENTARIO_DISENOS.md` - Inventario de diseños (ya creado)
- `MAPA_DISENOS_COMPONENTES.md` - Mapa de componentes (ya creado)
- `DECISIONES_VISUALES.md` - Por crear (pending designs)
- `docs/INDICE_DOCUMENTACION.md` - Índice maestro de documentación

---

**Estado actual:** Framework creado pero sin datos de comparación reales.  
**Fecha:** 2026-12-15  
**Acción pendiente:** Cargar diseños de Google Stitch para iniciar comparativa real

**Nota importante:** Este documento y los anteriores (INVENTARIO_DISENOS.md, MAPA_DISENOS_COMPONENTES.md) forman parte de la documentación de integración de Stitch. Hasta que lleguen los diseños oficiales, el frontend continuará con su implementación actual basada en el design system de Tailwind CSS y componentes React definidos.