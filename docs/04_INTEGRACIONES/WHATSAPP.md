# Integraciones — WhatsApp

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** NO_IMPLEMENTADA

## 1. Propósito

Documenta el estado real de la integración WhatsApp (adaptador, recepción, webhooks, validación, envío, conversaciones, consentimiento, conexión).

## 2. Estado real (evidencia de código)

- **backend/app/core/config.py:** variables `WHATSAPP_API_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_VERIFY_TOKEN` definidas como `Optional[str] = None`. Sin valores configurados.
- **backend/:** NO existe adaptador de WhatsApp, ni endpoint de recepción de mensajes, ni webhook de Meta, ni lógica de envío de mensajes, ni gestión de conversaciones, ni flujo de consentimiento.
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`. No hay endpoint `/whatsapp` ni `/webhooks/whatsapp` montado.
- **backend/app/api/v1/endpoints/webhooks.py:** existe archivo (321 líneas) con lógica genérica de webhook, pero NO está montado en el router (devuelve 404 en `/api/v1/webhooks`).
- **src/:** no existe página ni componente de WhatsApp/conversaciones en el frontend (páginas existentes: Dashboard, Products, MarketIntelligence).
- **.env / .env.example:** solo referencias comentadas a `WHATSAPP_API_TOKEN`; sin credenciales reales (por regla de seguridad no se agregan).

## 3. Qué está implementado

- Ningún componente funcional de WhatsApp.
- Solo placeholders de configuración vacíos en `config.py`.

## 4. Qué NO está implementado / limitaciones

- Adaptador WhatsApp Business Platform (Meta): no implementado.
- Recepción de mensajes: no implementado.
- Webhooks de WhatsApp: no implementados (ni validación de firma).
- Envío de mensajes: no implementado.
- Gestión de conversaciones: no implementado.
- Consentimiento / opt-in: no implementado.
- Estado real de conexión: inexistente (no hay cuenta de Meta Business configurada).
- Pruebas de sandbox: no ejecutadas.

## 5. Archivos relevantes

- `backend/app/core/config.py` (sección WhatsApp)
- `backend/app/api/v1/endpoints/webhooks.py` (no montado)
- `backend/app/api/v1/router.py`

## 6. Próximos pasos / bloqueos

- Bloqueado por terceros: requiere cuenta de Meta Business, WhatsApp Business Platform token, verificación de webhook y número de teléfono.
- Acción pendiente: implementar adaptador y webhook solo tras obtener credenciales de prueba; documentar estado real sin inventar conexión.

---
**Estado NEXUS-004:** NO_IMPLEMENTADA — sin adaptador, webhooks, envío, recepción, consentimiento ni conexión real.
