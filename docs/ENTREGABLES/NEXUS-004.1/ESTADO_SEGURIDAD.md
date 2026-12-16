# Estado de Seguridad — NEXUS-004.1

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.1  
**Estado:** PARCIAL (mejorado, sin credenciales reales ni secretos de producción)

## Autenticación

- `backend/app/api/v1/endpoints/auth.py` reescrito.
- `get_current_user` requiere siempre un token JWT válido. Se eliminó el fallback a usuario de demo (`DEMO_USER_CONTEXT`) que permitía acceso sin autenticar.
- Sin token o token inválido/expirado → `401 Unauthorized` (con `WWW-Authenticate: Bearer`).
- `login`: verifica credenciales contra la base de datos (`authenticate_user`) antes de emitir el JWT.
- `register`: crea usuario (contraseña hasheada con bcrypt) y su espacio de trabajo (organización); email único; slug único.
- `/me`: perfil del usuario autenticado.
- Tokens con expiración configurada (`ACCESS_TOKEN_EXPIRE_MINUTES`, algoritmo HS256, `SECRET_KEY`).
- Esquemas de seguridad en OpenAPI: `BearerAuth` (JWT) y `ApiKeyAuth` (X-API-Key).

## Autorización

- `require_role([roles])`: dependencia que exige rol permitido (admin/manager/etc.), devuelve `403` si no cumple.
- Endpoints de aprobaciones (`aprobar`/`rechazar`) protegidos: solo `admin`/`manager`.
- Endpoints de usuarios (`users.py`): listar (admin/manager), obtener/actualizar (admin o el propio usuario), eliminar (solo admin).
- Aislamiento de recursos por organización: consultas filtran por `workspace_id` del usuario (`User.workspaces.any(...)`); una organización no consulta ni modifica información de otra.
- No se permite auto-aprobación: el aprobador no puede ser el solicitante.

## Registro de auditoría

- Modelo `AuditLog` existente (usuario, acción, recurso, cambios, severidad, IP, user-agent, endpoint, método, request_id, session_id).
- Middleware de ID de correlación (`X-Request-ID`) en `backend/app/main.py`: genera/propaga ID de correlación, lo expone en `response.headers["X-Request-ID"]` y lo registra en logs de inicio/fin/error de cada solicitud.
- Global exception handler registra excepciones no controladas con traceback.

## Secretos y credenciales

- No se introdujeron credenciales ficticias en producción.
- `SECRET_KEY` tiene valor por defecto de desarrollo (`dev-secret-key-change-in-production`) — cambiar en producción.
- `PEY_WEBHOOK_SECRET`, `WHATSAPP_*`, `AWIN_*`, `AMAZON_*`: sin valores configurados (ninguna integración externa activa).
- `CVA_VAULT_PATH`: sin configurar.
- No se almacenan secretos, tokens ni datos personales innecesarios.

## Webhooks

- Infraestructura genérica montada (`WebhookEvent`): identificador de evento (`event_id`, único), validación de payload, validación de firma (HMAC), validación de timestamp (anti-replay), estado de procesamiento (`received`/`validated`/`processing`/`processed`/`failed`/`duplicate`/`ignored`), registro de errores, reintentos controlados (`retry_count`/`max_retries`).
- No se declara ninguna integración de WhatsApp, Pey/CoDi o afiliados activa.

## Limitaciones y riesgos

- No hay credenciales reales ni secretos de webhook configurados; cualquier operación externa fallaría o expondría datos.
- `SECRET_KEY` por defecto de desarrollo.
- No hay autorización a nivel de recurso granular más allá de roles y aislamiento por organización.
- No se implementó almacenamiento de tokens en httpOnly cookies (el frontend usa `localStorage` per el código existente; no se modificó para no reconstruir el frontend).

## Pruebas

`backend/tests/test_auth.py` y `backend/tests/test_approvals.py` cubren registro, login, `/me`, 401 sin token, roles y auto-aprobación denegada.
