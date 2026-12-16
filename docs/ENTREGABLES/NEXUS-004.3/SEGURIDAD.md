# Validación de Seguridad — NEXUS-004.3

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.3 — Fase C — Seguridad

## 1. SECRET_KEY y configuración de producción

Se implementó un validador en `backend/app/core/config.py` (`Settings._validate_production_secrets`) que rechaza el arranque de la aplicación cuando `ENVIRONMENT == "production"` y `SECRET_KEY` es el valor predeterminado de desarrollo (`dev-secret-key-change-in-production`).

**Pruebas:**
- `test_development_with_default_secret_is_accepted`: desarrollo con SECRET_KEY por defecto → aceptado
- `test_production_with_default_secret_is_rejected`: producción con SECRET_KEY por defecto → `ValueError`
- `test_production_with_secure_secret_is_accepted`: producción con SECRET_KEY segura → aceptado

**Nota:** `.env` no se sobrescribió (regla innegociable). La SECRET_KEY por defecto sigue presente en `.env` para desarrollo local. En producción debe configurarse una `SECRET_KEY` segura mediante variable de entorno.

## 2. Autenticación JWT

- `get_current_user` requiere siempre token JWT válido. Se eliminó el fallback a usuario de demo (`DEMO_USER_CONTEXT`) que existía en NEXUS-004.
- Sin token → `401 Unauthorized`
- Token inválido → `401 Unauthorized`
- Token expirado → `401 Unauthorized`
- Credenciales incorrectas → `401 Unauthorized`
- Tokens con expiración configurada (`ACCESS_TOKEN_EXPIRE_MINUTES`, algoritmo HS256)

## 3. Autorización por roles

- `require_role([roles])`: dependencia que exige rol permitido (admin/manager/etc.), devuelve `403` si no cumple.
- Endpoints de aprobaciones (`aprobar`/`rechazar`) protegidos: solo `admin`/`manager`.
- Endpoints de usuarios (`users.py`): listar (admin/manager), obtener/actualizar (admin o el propio usuario), eliminar (solo admin).

## 4. Aislamiento multi-organización

- Las consultas filtran por `workspace_id` del usuario (`User.workspaces.any(...)`).
- Una organización no consulta ni modifica información de otra.
- **Pruebas HTTP:** `test_cross_workspace_isolation` verifica que el usuario B no ve aprobaciones del usuario A y no puede aprobarlas (404).
- **Pruebas HTTP:** `test_no_self_approval` verifica que un usuario no apruebe su propia solicitud (403).

## 5. CORS

- `CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]`. Solo orígenes de desarrollo.

## 6. Webhooks

- `WebhookEvent`: `event_id` único, validación de firma (HMAC-SHA256), validación de timestamp (anti-replay, 5 minutos), estado de procesamiento (`received`/`validated`/`processing`/`processed`/`failed`/`duplicate`/`ignored`), registro de errores, reintentos controlados (`retry_count`/`max_retries`).
- **Pruebas HTTP:** recepción (200), idempotencia (evento duplicado → `already_processed`), campos obligatorios faltantes (400), timestamp viejo (401).

## 7. Registro de auditoría

- Modelo `AuditLog` (usuario, acción, recurso, cambios, severidad, IP, user-agent, endpoint, método, request_id, session_id).
- Middleware de ID de correlación (`X-Request-ID`) en `backend/app/main.py`: se propaga en `response.headers["X-Request-ID"]` y se registra en logs de inicio/fin/error de cada solicitud.

## 8. Almacenamiento de tokens (frontend)

**Estado:** El frontend almacena el token JWT en `localStorage` (código existente en `src/services/apiClient.ts`, no modificado para no reconstruir el frontend).

**Riesgos:**
- `localStorage` es accesible por cualquier script JavaScript en la página (riesgo de XSS).
- El token persiste tras cerrar el pestaña/navigador.
- No hay mecanismo de renovación automática (refresh token).

**Alternativas documentadas (no implementadas en esta fase):**
- Almacenamiento en cookies `HttpOnly`, `Secure`, `SameSite=Strict`.
- Implementación de CSRF protection si se usan cookies.
- Mecanismo de refresh token para rotación de access tokens.

**Decisión:** No se cambió el mecanismo de autenticación para garantizar que frontend y backend continúan funcionando sin modificar el frontend extensivamente. El riesgo está documentado.

## 9. Datos sensibles

- No se registran tokens, contraseñas ni secretos en los logs.
- El cliente de Ollama no registra el contenido de los prompts.
- `.env` no contiene credenciales reales (solo placeholders comentados).

## 10. Pruebas de seguridad

| Prueba | Archivo | Resultado |
|--------|---------|-----------|
| Login válido | test_auth.py / test_http_integration.py | PASSED |
| Login inválido | test_auth.py / test_http_integration.py | PASSED |
| Sin token → 401 | test_auth.py / test_http_integration.py | PASSED |
| Token inválido → 401 | test_auth.py / test_http_integration.py | PASSED |
| Token expirado → 401 | test_auth.py | PASSED |
| No auto-aprobación → 403 | test_http_integration.py | PASSED |
| Aislamiento multi-organización | test_http_integration.py | PASSED |
| SECRET_KEY producción rechazada | test_auth.py | PASSED |
| Webhook idempotencia | test_webhooks.py / test_http_integration.py | PASSED |
| Webhook anti-replay | test_webhooks.py / test_http_integration.py | PASSED |
