# Integraciones — Pey y CoDi

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** NO_IMPLEMENTADA

## 1. Propósito

Documenta el estado real de la integración Pey y CoDi (investigación de proveedores, abstracción de pagos, adaptadores, webhooks, idempotencia, separación comercio directo vs afiliados).

## 2. Estado real (evidencia de código)

- **backend/app/core/config.py:** variables `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_WEBHOOK_SECRET` definidas como `Optional[str] = None`; `PEY_SANDBOX = True`; `PEY_BASE_URL = "https://api.sandbox.pey.mx"`. Sin credenciales configuradas.
- **backend/:** NO existe adaptador de Pey, ni de CoDi (Banco de México), ni abstracción de pagos unificada, ni webhook de pagos, ni lógica de idempotencia.
- **backend/app/models/payment.py:** modelo de datos de pagos/transacciones existe (221 líneas), pero no hay servicio ni adaptador que lo use.
- **backend/app/api/v1/endpoints/payments.py:** existe archivo (562 líneas) con endpoints de pagos, transacciones, webhooks, reconciliación y pruebas de conexión, pero NO está montado en `router.py` (404 en `/api/v1/payments`).
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`.
- **src/services/mockData.ts:** el frontend simula pagos/transacciones con datos de prueba; no hay conexión a Pey/CoDi real.
- Separación comercio directo y afiliados: no implementada en código (solo planteada documentalmente en MATRIZ_PROVEEDORES.md).

## 3. Qué está implementado

- Modelo de datos de pagos (`payment.py`).
- Placeholders de configuración Pey/CoDi en `config.py` (sandbox, sin credenciales).
- Archivo de endpoints de pagos definido pero no montado.

## 4. Qué NO está implementado / limitaciones

- Adaptador Pey (API oficial): no implementado.
- Adaptador CoDi (Banco de México): no implementado.
- Abstracción de pagos unificada: no implementada.
- Webhooks de Pey/CoDi: no implementados.
- Idempotencia de pagos: no implementada.
- Estados de conexión reales: inexistentes (sin credenciales).
- Pruebas de sandbox: no ejecutadas.
- Separación comercio directo vs afiliados: no implementada en código.

## 5. Archivos relevantes

- `backend/app/core/config.py` (sección Pey/CoDi)
- `backend/app/models/payment.py`
- `backend/app/api/v1/endpoints/payments.py` (no montado)
- `backend/app/api/v1/router.py`

## 6. Próximos pasos / bloqueos

- Bloqueado por terceros: requiere credenciales de Pey, acceso a CoDi/Banco de México y sandbox.
- No ejecutar operaciones financieras reales ni transacciones con usuarios reales.
- Acción pendiente: documentar estado real; implementar adaptadores solo tras verificación en sandbox.

---
**Estado NEXUS-004:** NO_IMPLEMENTADA — sin adaptadores Pey/CoDi, webhooks, idempotencia ni separación comercio directo/afiliados en código.
