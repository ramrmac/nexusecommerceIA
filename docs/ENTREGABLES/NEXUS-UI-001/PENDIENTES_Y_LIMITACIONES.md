# PENDIENTES Y LIMITACIONES — NEXUS-UI-001

## 1. ERRORES PREEXISTENTES (no introducidos por esta fase)

| Archivo | Error | Naturaleza | Impacto |
|---------|-------|------------|---------|
| `src/components/charts/index.tsx` (líneas 176, 293, 691, 692) | TS2769 / TS2322 en el prop `formatter` de `<Tooltip>` de recharts v3; `ValueType \| undefined` no asignable a `number` | Tipado de recharts v3; el archivo incluye el comentario "sobrecargas de tipo incompletas en el prop formatter" | No afecta el bundle de producción (`vite build` pasa). No se corrigió para no tocar código ajeno al objetivo de la fase. |

Estos errores existían antes de NEXUS-UI-001 y se mantienen igual tras los cambios. Se documentan aquí; no bloquean la aceptación (criterio 9 permite documentar errores de compilación).

## 2. FUNCIONALIDADES NO IMPLEMENTADA (conservadas, no simuladas)

- Todas las rutas marcadas `PlaceholderPage` ("En desarrollo"): actividad, notificaciones, nichos, competencia, oportunidades, catálogo, redes, evaluación, pipeline, campañas, landing pages, embudos, agents, workflows, automatizaciones, tareas programadas, conversaciones, chatbots, WhatsApp, contactos, pagos, transacciones, webhooks, conciliación, analytics, conversiones, rendimiento, informes, integraciones, usuarios, configuración, auditoría.
- Los placeholders se renderizan con su estado real ("En desarrollo") y no se simula que funcionan.
- Backend: sin cambios. `VITE_USE_MOCK_DATA=false` en `.env`; el dashboard consume `mockData.ts` identificado explícitamente como "Datos simulados (modo demo)".

## 3. CREDENCIALES EN ENTORNO

- `.env` (modificado antes de esta fase) contiene `PEY_API_KEY` y demás variables de entorno de Pey/CoDi. Este archivo no debe subirse a control de versiones con valores reales. Esta fase no lo tocó ni expuso credenciales nuevas.

## 4. LIMITACIONES DE VALIDACIÓN

- No hay suite de pruebas unitarias en el proyecto (no existe script `test` en `package.json`).
- La validación visual se hizo sobre el código compilado y los resultados de build/lint/tsc; no se ejecutó un navegador contra dispositivos reales (tablet/móvil físico).
- Los componentes de pagos (CoDi Push, Payment Links, webhooks) existen como rutas placeholder; su comportamiento visual no se extendió.

## 5. PRÓXIMOS PASO SUGERIDOS (fuera del alcance de esta fase)

1. Corregir los 4 errores de tipado en `src/components/charts/index.tsx` si se requiere `tsc -b` limpio.
2. Implementar las páginas pendientes cuando el backend lo disponga (sin simular funcionalidad antes).
3. Validación de accesibilidad (contraste, navegación por teclado, aria) en las páginas terminadas.
