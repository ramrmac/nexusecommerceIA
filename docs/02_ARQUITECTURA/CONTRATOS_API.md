# Contratos API - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-002 (Fundación Técnica)  
**Estado:** ✅ Contratos definidos y documentados

## 1. Prefijo y Versión

| Prefijo | Versión | Documentación |
|---------|---------|---------------|
| `/api/v1` | v1.0 | `docs/02_ARQUITECTURA/CONTRATOS_API.md` |

## 2. Endpoints Implementados

### 1.1 Health Check Endpoints

| Endpoint | Método | Autenticación | Respuesta exitosa | Errores |
|----------|--------|---------------|-----------------|---------|
| `/health` | GET | None | `{"status":"healthy","app":"Nexus Affiliate Commerce AI","version":"0.1.0","environment":"development"}` | 500 error interno |
| `/health/db` | GET | None | `{"status":"healthy","database":"connected"}` | 503 DB disconnected |
| `/api/v1/health/` | GET | None | Igual que `/health` | — |

**Descripción:** Endpoints de salud del sistema. Sin requisitos de autenticación. Ideales para load balancers, Kubernetes liveness/readiness probes, y monitoreo.

### 1.2 Autenticación Endpoints

| Endpoint | Método | Autenticación | Request | Response | Descripción |
|----------|--------|---------------|---------|----------|-------------|
| `/api/v1/auth/login` | POST | Modo demo (token vacío/no auth retorna user demo) | `{"email":"demo@nexuscommerce.ai"}` | `{"access_token":"jwt-jwt","expires_in":3600}` | Login modo demo. Credenciales reales pending NEXUS-004. |
| `/api/v1/auth/register` | POST | None (pending) | — | — | Registro usuario. Pendiente implementar NEXUS-004. |

**Descripción:** Endpoints de autenticación. Actualmente modo demo - cualquier request (incluyendo sin auth) retorna user demo con token JWT. Credenciales reales requerirán OAuth2 / proveedor identidad.

### 1.3 Usuarios Endpoints

| Endpoint | Método | Autenticación | Respuesta | Descripción |
|----------|--------|---------------|-----------|-------------|
| `/api/v1/users/me` | GET | Bearer token (demo válido) | User completo | Obtener perfil del usuario autenticado |
| `/api/v1/users/workspaces` | GET | Bearer token | List workspaces | Listar workspaces del usuario |
| `/api/v1/users/workspaces` | POST | Bearer token | Crear workspace | Crear nuevo workspace/organization |

**Descripción:** Endpoints de gestión de usuarios y organizaciones. Requiere token de auth (modo demo válido).

## 3. Modelos de Datos (Schemas)

### 3.1 User Schema

| Campo | Tipo | Nullable | Descripción |
|-------|------|----------|-------------|
| `id` | UUID | No | Identificador único |
| `email` | String | No | Correo electrónico |
| `full_name` | String | No | Nombre completo |
| `role` | ENUM | No | ADMIN, MANAGER, OPERATOR, VIEWER, DEVELOPER |
| `status` | ENUM | No | ACTIVE, INACTIVE, SUSPENDED, PENDING_VERIFICATION |
| `avatar_url` | String | Sí | URL del avatar |
| `email_verified` | Boolean | No | Si el email fue verificado |
| `last_login` | ISODateString | Sí | Marca de último login |
| `workspaces` | List[UUID] | Sí | IDs de workspaces del usuario |

### 3.2 Workspace Schema

| Campo | Tipo | Nullable | Descripción |
|-------|------|----------|-------------|
| `id` | UUID | No | Identificador único |
| `name` | String | No | Nombre del workspace |
| `slug` | String | No | Identificador legible |
| `description` | String | Sí | Descripción opcional |
| `logo_url` | String | Sí | URL del logo |
| `is_active` | Boolean | No | Estado activo/inactivo |
| `owner_id` | UUID | No | ID del usuario propietario |
| `created_at` | ISODateString | No | Marca de creación |
| `updated_at` | ISODateString | No | Marca de última actualización |

### 3.3 Auth Schema

| Campo | Tipo | Nullable | Descripción |
|-------|------|----------|-------------|
| `access_token` | String | No | JWT token |
| `token_type` | String | No | Siempre "bearer" |
| `expires_in` | Integer | No | Segundos hasta expiración |

### 3.3 Error Schemas

| Código | Modelo | Campos |
|--------|--------|--------|
| 401 | `AuthError` | `detail: string` (ej. "Not authenticated") |
| 404 | `NotFoundError` | `detail: string` (ej. "User not found") |
| 500 | `InternalError` | `error: string`, `message: string`, `path: string` (solo DEBUG) |

## 4. Contratos de Request/Response

### 4.1 Request Standards

| Campo | Formato | Descripción |
|-------|---------|-------------|
| `Content-Type` | `application/json` | Todas las peticiones POST/PUT/DELETE |
| `Accept` | `application/json` | Todas las respuestas |
| `Authorization` | `Bearer <token>` | Modo auth (demo acepta vacío/token inválido) |
| `X-Request-ID` | UUID opcional | Para tracing y logging |

### 4.2 Response Standards

| Campo | Formato | Descripción |
|-------|---------|-------------|
| `status_code` | Integer | Código HTTP respuesta |
| `timestamp` | ISO 8601 | Cuándo se generó la respuesta |
| `data` | Object | Datos de la respuesta (cuando aplica) |
| `errors` | List[Error] | Lista de errores (cuando aplica) |
| `metadata` | Object | Metadata pagination, counts, etc. |

### 4.3 Error Response Format

```json
{
  "error": "Internal server error",
  "message": "Detailed error message (DEBUG only)",
  "path": "/api/v1/products",
  "status_code": 500
}
```

**NOTA:** `message` y `path` solo aparecen cuando `settings.DEBUG = True`. En producción ocultan información sensible.

## 5. Paginación

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `page` | Integer | 1 | Número de página |
| `page_size` | Integer | 20 | Elementos por página (máx: 100) |
| `total` | Integer | — | Total de elementos disponibles |
| `total_pages` | Integer | — | Total de páginas calculadas |

**Ejemplo:**
```
GET /api/v1/products?page=1&page_size=20
Response: { "data": [...], "total": 150, "page": 1, "page_size": 20, "total_pages": 8 }
```

## 6. Filtros y Query Parameters

| Parámetro | Tipo | Descripción |
|-----------|------|-----------|
| `search` | String | Búsqueda en nombre/descripción |
| `status` | ENUM | Filtrar por estado (active, inactive, etc.) |
| `role` | ENUM | Filtrar por rol de usuario |
| `page` | Integer | Paginación |
| `page_size` | Integer | Tamaño de página |

## 6. Autenticación y Autorización

### 6.1 Modo Demo (Actual)

| Escenario | Resultado |
|-----------|-----------|
| Sin token Authorization header | Retorna user demo + JWT token |
| Token inválido / expirado | Retorna user demo + JWT token |
| Token válido (aún no implementado) | Retorna user real |

**Detalles:**
- `oauth2_scheme` es `OptionalOAuth2PasswordBearer` (custom)
- Si `token` es `None` o `""`, retorna `DEMO_USER_CONTEXT`
- Si `token` es inválido (excepción), también retorna `DEMO_USER_CONTEXT`
- Token JWT generado con `settings.SECRET_KEY` y `algorithm=HS256`
- `expires_in: 3600` (1 hora)

### 6.2 Producción (Pending)

| Escenario | Requerido |
|-----------|-----------|
| OAuth2 con proveedor identidad | ⏳ Pendiente NEXUS-004 |
| JWT con firma real | ⏳ Pendiente |
| Refresh tokens | ⏳ Pendiente |
| Revocación de tokens | ⏳ Pendiente |

## 7. Versionado API

| Formato | Ejemplo |
|---------|---------|
| URL versioning | `/api/v1/products`, `/api/v2/products` |
| Content Negotiation | `Accept: application/vnd.nexus-v1+json` |
| Deprecation | `Deprecation: true` headers para v1 → v2 migration |

**Actual:** v1 es el versión activa. v2 planning para cuando requiera breaking changes.

## 8. Seguridades

| Aspecto | Implementación | Estado |
|---------|----------------|--------|
| CORS | Configurado en `settings.CORS_ORIGINS` | ✅ |
| HTTPS | Desarrollo local (HTTP), producción (HTTPS) | ⏳ Pendiente |
| Input Validation | Pydantic schemas en todos endpoints | ✅ |
| Rate Limiting | ⏳ Pendiente (middleware) | ⏳ |
| Secret Management | Variables de entorno `.env` | ✅ |
| HelmetHeaders | ⏳ Pendiente | ⏳ |
| SQL Injection Prevention | SQLAlchemy parameterized queries | ✅ |
| XSS Prevention | Jinja2 auto-escape + React DOMSanitizer | ⏳ |

## 8. Roadmap de Endpoints

| Fase | Endpoints a Implementar | Prioridad |
|------|------------------------|-----------|
| **NEXUS-002** | Health, auth demo, users/me, workspaces | Alta |
| **NEXUS-003** | Products CRUD, market opportunities list | Alta |
| **NEXUS-004** | Payments (Pey/CoDi real), payments/webhooks | Media |
| **NEXUS-005** | Conversations, leads, campaigns | Media |
| **NEXUS-006** | Analytics reports, export functions | Baja |

---
**Contratos API NEXUS-002: ✅ DOCUMENTADOS**  
**Endpoints Implementados:** 7+ endpoints críticos  
**Autenticación:** Modo demo operativo  
**Formato:** JSON + OpenAPI 3.1.0  
**Paginación:** Estándar page/page_size  
**Validación:** Pydantic schemas en todos endpoints  

---
**Fecha:** 2026-12-15  
**Arquitecto:** PI + Nemotron 3 Ultra 550B-A55B  
**Validado por:** Inspección de endpoints reales y documentación OpenAPI generada automáticamente
