# Integraciones — Redes de Afiliados

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** SOLO_DOCUMENTADA

## 1. Propósito

Documenta el estado real de las redes de afiliados (Amazon Afiliados, Awin, CJ Affiliate, Impact, Rakuten, Hotmart, Mercado Libre Afiliados, ShareASale, ComisiónMétrica) dentro de NEXUS-004.

## 2. Estado real (evidencia de código)

- **docs/04_INTEGRACIONES/MATRIZ_PROVEEDORES.md:** matriz de proveedores afiliados creada. Todos los proveedores tienen estado `INVESTIGADA` (documentación oficial consultada pendiente; credenciales y acceso no verificados).
- **backend/app/core/config.py:** variables de entorno `AWIN_API_TOKEN`, `AWIN_PUBLISHER_ID`, `AMAZON_ASSOCIATES_TAG`, `AMAZON_ACCESS_KEY`, `AMAZON_SECRET_KEY` definidas como `Optional[str] = None`. No hay credenciales configuradas.
- **backend/:** NO existe código de adaptador de redes afiliadas (ni Amazon, ni Awin, ni ningún otro).
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`. No hay endpoint de afiliados/redes montado.
- **src/services/mockData.ts:** el frontend usa datos simulados (`getMockAffiliateProducts`, `getMockAffiliateNetworks`) con redes "Awin" y "Amazon Afiliados". No hay conexión a API real.
- **.env:** `VITE_USE_MOCK_DATA=false`, pero las páginas del frontend leen directamente de `mockData` y no consumen `apiClient` con credenciales reales.

## 3. Qué está implementado

- Matriz documental de proveedores afiliados (estado `INVESTIGADA`).
- Placeholders de configuración en `config.py` (sin valores).
- Datos simulados de productos y redes en el frontend.

## 4. Qué NO está implementado / limitaciones

- No hay adaptador/conector de ninguna red afiliada.
- No hay autenticación OAuth/API-key contra redes reales.
- No hay generación de enlaces de tracking, ni consulta de comisiones, ni reportes.
- No hay sincronización de catálogo de productos desde proveedor real.
- No hay webhooks de redes afiliadas.
- Todas las redes siguen en `INVESTIGADA`; ninguna está `AUTENTICADA`, `PROBADA_EN_SANDBOX` ni `VALIDADA_EN_PRODUCCIÓN`.

## 5. Archivos relevantes

- `docs/04_INTEGRACIONES/MATRIZ_PROVEEDORES.md`
- `backend/app/core/config.py` (sección Affiliate Networks)
- `src/services/mockData.ts`
- `src/services/apiClient.ts` (endpoints declarados `/products/*` sin backend montado)

## 6. Próximos pasos / bloqueos

- Bloqueado por terceros: requiere documentación oficial, cuentas de sandbox y credenciales reales de cada red.
- Acción pendiente: implementar adaptadores solo tras verificación oficial; no declarar integración sin sandbox aprobado.

---
**Estado NEXUS-004:** SOLO_DOCUMENTADA — sin adaptadores implementados ni credenciales verificadas.
