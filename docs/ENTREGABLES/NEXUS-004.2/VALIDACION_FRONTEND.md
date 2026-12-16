# Validación Frontend — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2 — Fase D — Frontend y backend

## 1. Auditoría de archivos

| Archivo | Estado | Observación |
|---------|--------|-------------|
| `src/services/apiClient.ts` | Existe | Cliente axios con `VITE_API_BASE_URL` e `VITE_USE_MOCK_DATA`. Interceptores de auth y errores. |
| `src/services/mockData.ts` | Existe | Datos simulados (dashboard, productos, nichos, etc.). Comentado como demostración. |
| `.env` | No modificado | `VITE_USE_MOCK_DATA=false` (regla: no sobrescribir). |
| `src/pages/Dashboard.tsx` | Existe | Usa `mockData` directamente. |
| `src/pages/Products.tsx` | Modificado | Consume `/api/v1/products` del backend real cuando no está en modo mock; usa `mockData` en modo mock; indica origen. |
| `src/pages/MarketIntelligence.tsx` | Existe | Usa `mockData` directamente. |

## 2. Escenario A: `VITE_USE_MOCK_DATA=true`

- `apiClient.isMockMode()` devuelve `true`; `apiClient` lanza al intentar llamadas HTTP (fuerza uso de mockData).
- Las páginas usan `mockData` (datos simulados).
- Comportamiento: real y explícito (datos simulados).

## 3. Escenario B: `VITE_USE_MOCK_DATA=false`

- `apiClient.isMockMode()` devuelve `false`; `apiClient` puede llamar al backend real.
- **Products.tsx**: consulta `/api/v1/products` del backend real; si falla, muestra error; indica "Datos reales del backend (API)" o "Datos simulados (modo demo)".
- **Dashboard.tsx y MarketIntelligence.tsx**: siguen usando `mockData` porque no existen endpoints backend para todos sus datos (kpis, insights, campaigns, nichos). No se conectan a endpoints inexistentes (regla de Fase D). Indican "Datos simulados (modo demo)".

## 4. Indicador de origen (agregado en Fase D)

Cada página muestra claramente el origen de los datos:
- `Products`: "Datos reales del backend (API)" / "Datos simulados (modo demo)".
- `Dashboard`: "Datos simulados (modo demo)".
- `MarketIntelligence`: "Datos simulados (modo demo)".

## 5. Manejo de errores y estados

| Aspecto | Estado |
|---------|--------|
| Carga | Skeleton/estado de carga en las tres páginas. |
| Errores de red | Products captura errores de red y los muestra (`backendError`). Dashboard/MarketIntolerance usan mockData (sin red). |
| Respuestas vacías | Products maneja lista vacía de productos. |
| Errores de red | Products captura errores de red y los muestra (`backendError`). |
| 401/403 | apiClient interceptor redirige a `/login` en 401. |
| Tipos TypeScript | Alineados con contratos del backend (productos). |

## 6. Conclusión Fase D

- El frontend puede consumir productos desde el backend real (modo `VITE_USE_MOCK_DATA=false`).
- El modo mock tiene comportamiento explícito y reversible (`VITE_USE_MOCK_DATA`).
- Las páginas identifican si muestran datos reales o simulados.
- No se conectaron páginas a endpoints inexistentes ni se inventaron datos reales.
- No se modificó `.env` ni se reinició `nexus.db`.
