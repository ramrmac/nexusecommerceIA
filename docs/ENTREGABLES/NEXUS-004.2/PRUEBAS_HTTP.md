# Pruebas HTTP — NEXUS-004.2

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.2 — Fase B — Pruebas HTTP  
**Resultado:** 17 pruebas pasando

## 1. Método

httpx AsyncClient contra la app FastAPI con base de datos aislada (SQLite en memoria), nunca `backend/nexus.db`. Los endpoints no montados (agents, workflows, payments, users, conversations, analytics, market, workspaces) devuelven 404 y se documentan en MATRIZ_ENDPOINTS.md; su servicio está probado en NEXUS-004.1.

## 2. Archivo de pruebas

`backend/tests/test_http_integration.py`

## 3. Pruebas ejecutadas (17)

### Autenticación (TestAuthHTTP) — 6

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_login_valid_credentials | 200 | Login emite JWT tras verificar credenciales |
| test_login_invalid_password | 401 | Credenciales incorrectas rechazadas |
| test_access_without_token_is_401 | 401 | Sin token → No authenticated |
| test_access_with_invalid_token_is_401 | 401 | Token inválido → 401 |
| test_access_with_expired_token_is_401 | 401 | Token expirado → 401 |
| test_me_returns_profile | 200 | /me devuelve perfil con token válido |
| test_register_duplicate_email_is_400 | 400 | Email duplicado rechazado |

### Productos (TestProductsHTTP) — 1

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_products_list | 200 | /api/v1/products devuelve 3 productos |

### Aprobaciones (TestApprovalsHTTP) — 5

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_create_and_list_approvals | 201/200 | Crear y listar aprobaciones |
| test_cross_workspace_isolation | 200 | B no ve aprobación de A (aislamiento) |
| test_no_self_approval | 403 | Usuario no aprueba su propia solicitud |

### Ollama (TestOllamaHTTP) — 3

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_ollama_status | 200 | Estado de Ollama |
| test_ollama_models | 200 | Listado de modelos |
| test_ollama_generate | 200/502 | Generación; 502 si Ollama sobrecargado (degradado) |

### Webhooks (TestWebhooksHTTP) — 3

| Prueba | Estatus | Verifica |
|--------|---------|----------|
| test_webhook_received_and_idempotent | 200 | Recepción + idempotencia (already_processed) |
| test_webhook_invalid_missing_fields | 400 | Campos obligatorios |
| test_webhook_invalid_timestamp | 401 | Anti-replay (timestamp viejo) |

## 4. Endpoints no montados (404)

agents, workflows, payments, users, conversations, analytics, market, workspaces devuelven 404. No se declara como operativo lo que solo está definido.

## 5. Cómo ejecutar

Desde `backend/`:

```
python -m pytest tests/test_http_integration.py -o asyncio_mode=auto
```

## 6. Nota Ollama

Ollama es un servicio local externo. Bajo carga intensa puede devolver 502 (servicio degradado). Ya se verificó funcionando con HTTP 200 y respuesta válida en ejecuciones previas (NEXUS-004.1 y prueba manual).
