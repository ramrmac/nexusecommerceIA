# Integraciones — Webhooks

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** IMPLEMENTADA_NO_VERIFICADA

## 1. Propósito

Documenta el estado real de los webhooks (definición, ejecución, validación de firmas, protección, auditoría, eventos de pago y WhatsApp).

## 2. Estado real (evidencia de código)

- **backend/app/api/v1/endpoints/webhooks.py:** existe archivo (321 líneas) con lógica de recepción de eventos de webhook, validación de firma (`webhook_event.error_message = "Invalid signature"`), disparo de workflows y registro de eventos. NO está montado en `backend/app/api/v1/router.py`.
- **backend/app/api/v1/router.py:** solo monta `/health` y `/products`. `/api/v1/webhooks` devuelve 404.
- **backend/app/core/config.py:** `PEY_WEBHOOK_SECRET` definido como `Optional[str] = None` (sin valor); no hay `WHATSAPP_WEBHOOK_SECRET` ni secretos de webhook de terceros configurados.
- **backend/app/models/audit.py:** modelo de auditoría existe (70 líneas) para registrar eventos.
- **Prueba de ejecución:** el servidor backend arrancó y respondió `/health` y `/health/db`, pero `/api/v1/webhooks` no está disponible (404).
- No hay webhook externo configurado (ni de Pey, ni de WhatsApp, ni de redes afiliadas) apuntando a este backend.

## 3. Qué está implementado

- Lógica de recepción y validación de firma de webhook en `webhooks.py` (no expuesta).
- Modelo de auditoría para registro de eventos.
- Endpoint de health operativo.

## 4. Qué NO está implementado / limitaciones

- Webhook no montado en el router (404): no recibe eventos externos.
- Secretos de webhook no configurados (`PEY_WEBHOOK_SECRET = None`).
- Validación de eventos entrante no probada (sin webhook real).
- Protección de webhooks (replay, firma, IP) no verificable sin endpoint montado.
- Auditoría de webhooks: modelo existe, sin eventos registrados.
- No hay webhooks de Pey/CoDi, WhatsApp ni redes afiliadas configurados.

## 5. Archivos relevantes

- `backend/app/api/v1/endpoints/webhooks.py`
- `backend/app/api/v1/router.py`
- `backend/app/core/config.py`
- `backend/app/models/audit.py`

## 6. Próximos pasos / bloqueos

- Bloqueado por terceros: requiere secretos de webhook de proveedores externos y URLs públicas para recibir eventos.
- Acción pendiente: montar el router de webhooks y configurar secretos solo cuando haya proveedores con los que integrar.

---
**Estado NEXUS-004:** IMPLEMENTADA_NO_VERIFICADA — lógica de webhook definida pero no montada, sin secretos, sin eventos reales y sin pruebas de validación.
