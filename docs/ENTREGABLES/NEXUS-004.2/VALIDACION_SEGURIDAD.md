# Validación de Seguridad — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2 — Fase E — Seguridad

## 1. Autenticación (verificada con pruebas HTTP)

| Escenario | Estatus | Prueba |
|-----------|---------|--------|
| Login con credenciales válidas | 200 + JWT | `test_http_integration.py::TestAuthHTTP::test_login_valid_credentials` |
| Login con contraseña inválida | 401 | `test_login_invalid_password` |
| Acceso sin token | 401 | `test_access_without_token_is_401` |
| Token inválido | 401 | `test_access_with_invalid_token_is_401` |
| Token expirado | 401 | `test_access_with_expired_token_is_401` |
| Perfil con token válido | 200 | `test_me_returns_profile` |
| Registro duplicado | 400 | `test_register_duplicate_email_is_400` |

- `get_current_user` requiere siempre token JWT válido (se eliminó el fallback a usuario demo de NEXUS-004).
- Los tokens se emiten tras verificar credenciales contra la base de datos (`authenticate_user`).
- Expiración configurada (`ACCESS_TOKEN_EXPIRE_MINUTES`, HS256).

## 2. Autorización por roles y aislamiento multi-organización

| Escenario | Estatus | Prueba |
|-----------|---------|--------|
| `require_role([ADMIN, MANAGER])` protege aprobar/rechazar | implementado | `endpoints/approvals.py` |
| No auto-aprobación (requester == approver) | 403 | `test_no_self_approval` |
| Aislamiento: B no ve aprobación de A | 200, lista vacía de A | `test_cross_workspace_isolation` |
| Usuario sin workspace | 400 | `create_approval` valida workspaces |

- Los consultas filtran por `workspace_id` del usuario (`User.workspaces.any(...)`).
- Una organización no consulta ni modifica información de otra.

## 3. Secretos y configuración

- `SECRET_KEY` tiene valor por defecto de desarrollo (`dev-secret-key-change-in-production`). Es un placeholder obvio; no se debe usar en producción.
- `PEY_WEBHOOK_SECRET`, `WHATSAPP_*`, `AWIN_*`, `AMAZON_*`: sin valores (ninguna integración externa activa).
- No se introdujeron credenciales ficticias en producción.
- `CVA_VAULT_PATH`: sin configurar.

## 4. CORS

- `CORS_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]`. Solo orígenes de desarrollo.

## 5. Validación de webhooks e idempotencia

| Escenario | Estatus | Prueba |
|-----------|---------|--------|
| Webhook recibido y procesado | 200 | `test_webhook_received_and_idempotent` |
| Evento duplicado (idempotencia) | 200 `already_processed` | `test_webhook_received_and_idempotent` |
| Campos obligatorios faltantes | 400 | `test_webhook_invalid_missing_fields` |
| Timestamp viejo (anti-replay) | 401 | `test_webhook_invalid_timestamp` |

- `WebhookEvent`: `event_id` único, validación de firma (HMAC), validación de timestamp, estado de procesamiento, reintentos (`retry_count`/`max_retries`).

## 6. Registro de auditoría

- Modelo `AuditLog` (usuario, acción, recurso, cambios, severidad, IP, user-agent, endpoint, método, request_id, session_id).
- Middleware de ID de correlación (`X-Request-ID`) en `app/main.py`: se propaga en `response.headers["X-Request-ID"]` y se registra en logs de inicio/fin/error de cada solicitud.

## 7. Riesgos de seguridad (pendientes)

- `SECRET_KEY` por defecto de desarrollo: no desplegar en producción sin cambiarlo.
- No hay credenciales reales ni secretos de webhook configurados.
- No hay autorización a nivel de recurso granular más allá de roles y aislamiento por organización.
- El frontend almacena el token en `localStorage` (código existente, no modificado para no reconstruir el frontend).

## 8. Conclusión

La autenticación y autorización están verificadas con pruebas HTTP. El aislamiento multi-organización tiene pruebas. No existen fallos críticos de seguridad demostrados en el alcance de NEXUS-004.2.
