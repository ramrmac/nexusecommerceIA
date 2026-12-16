# Validación Frontend — NEXUS-004.3

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.3 — Fase F — Frontend

## 1. Auditoría de archivos

| Archivo | Estado | Observación |
|---------|--------|-------------|
| `src/services/apiClient.ts` | Existe (no modificado) | Cliente axios con `VITE_API_BASE_URL` e `VITE_USE_MOCK_DATA`. Interceptores de auth y errores. |
| `src/services/mockData.ts` | Existe (no modificado) | Datos simulados. Comentado como demostración. |
| `.env` | No modificado | `VITE_USE_MOCK_DATA=false` (regla: no sobrescribir). |
| `src/pages/Dashboard.tsx` | Modificado | Usa `mockData` directamente. Se añadió indicador de origen "Datos simulados (modo demo)". |
| `src/pages/Products.tsx` | Modificado | Consume `/api/v1/products` del backend real cuando `VITE_USE_MOCK_DATA` no está en modo mock. Usa `mockData` en modo mock. Indica origen. Maneja errores de red. |
| `src/pages/MarketIntelligence.tsx` | Modificado | Usa `mockData` directamente. Se añadió indicador de origen "Datos simulados (modo demo)". |

## 2. Escenario A: `VITE_USE_MOCK_DATA=true`

- `apiClient.isMockMode()` devuelve `true`; `apiClient` lanza al intentar llamadas HTTP (fuerza uso de mockData).
- Las páginas usan `mockData` (datos simulados).
- Comportamiento: real y explícito (datos simulados).
- Los indicadores de origen muestran "Datos simulados (modo demo)".

## 3. Escenario B: `VITE_USE_MOCK_DATA=false`

- `apiClient.isMockMode()` devuelve `false`; `apiClient` puede llamar al backend real.
- **Products.tsx**: consulta `/api/v1/products` del backend real; si falla, muestra error; indica "Datos reales del backend (API)".
- **Dashboard.tsx y MarketIntelligence.tsx**: siguen usando `mockData` porque no existen endpoints backend para todos sus datos (kpis, insights, campaigns, nichos). No se conectan a endpoints inexistentes (regla de Fase D). Indican "Datos simulados (modo demo)".

## 4. Indicador de origen (agregado en NEXUS-004.1 y mantenido en NEXUS-004.3)

Cada página muestra claramente el origen de los datos:
- `Products`: "Datos reales del backend (API)" / "Datos simulados (modo demo)" + manejo de errores de red.
- `Dashboard`: "Datos simulados (modo demo)".
- `MarketIntelligence`: "Datos simulados (modo demo)".

## 5. Manejo de errores y estados

| Aspecto | Estado |
|---------|--------|
| Carga | Skeleton/estado de carga en las tres páginas. |
| Errores de red | Products captura errores de red y los muestra (`backendError`). Dashboard/MarketIntelligence usan mockData (sin red). |
| Respuestas vacías | Products maneja lista vacía de productos. |
| 401/403 | apiClient interceptor redirige a `/login` en 401. |
| Tipos TypeScript | Alineados con contratos del backend (productos). |
| Build de Vite | Exitoso (`dist/` generado). |
| TypeScript | 9 errores preexistentes en `charts/index.tsx` (formatter overload de recharts, no afectan al runtime, documentados como no críticos). |

## 6. Módulos sin interfaz funcional

Los siguientes módulos del backend no tienen interfaz de frontend asociada (endpoints no montados, 404):
- Agentes (endpoints CRUD existen pero no montados)
- Workflows (endpoints CRUD existen pero no montados)
- Pagos (endpoints existen pero no montados)
- Usuarios (endpoints existen pero no montados)
- Conversaciones (endpoints existen pero no montados)
- Analítica (endpoints existen pero no montados)
- Market (endpoints existen pero no montados)
- Workspaces (endpoints existen pero no montados)

## 7. Conclusión

- El frontend puede consumir productos desde el backend real (modo `VITE_USE_MOCK_DATA=false`).
- El modo mock tiene comportamiento explícito y reversible.
- Las páginas identifican si muestran datos reales o simulados.
- No se conectaron páginas a endpoints inexistentes ni se inventaron datos reales.
- No se modificó `.env`.
