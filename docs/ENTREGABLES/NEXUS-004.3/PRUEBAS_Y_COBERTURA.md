# Pruebas y Cobertura — NEXUS-004.3

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004.3 — Fase E — Pruebas y recuento

## 1. Recuento de pruebas

**Total de archivos de prueba:** 13  
**Total de pruebas descubiertas:** 63  
**Total de pruebas ejecutadas:** 63  
**Total de pruebas únicas:** 63  
**Pruebas aprobadas:** 63  
**Pruebas fallidas:** 0  
**Pruebas omitidas:** 0  
**Pruebas repetidas o parametrizadas:** 0  
**Cobertura:** No se generó reporte de cobertura (no configurado en el proyecto)

## 2. Archivos de prueba

| # | Archivo | Pruebas | Descripción |
|---|---------|---------|-------------|
| 1 | `test_health.py` | 6 | Health check, base de datos, readiness, liveness, Ollama health |
| 2 | `test_db.py` | 2 | Esquema de usuarios, persistencia aislada (no `nexus.db`) |
| 3 | `test_products.py` | 3 | Listado productos, esquema, paginación |
| 4 | `test_auth.py` | 6 | Servicio token, registro, login, /me, 401 sin token, validación SECRET_KEY producción |
| 5 | `test_ollama.py` | 3 | Estado Ollama, listado modelos, generación |
| 6 | `test_delegation.py` | 4 | Enrutamiento modelos, delegación clasificación, delegación análisis, obtener/listar |
| 7 | `test_agents.py` | 3 | Research agent, product analysis, analytics (real vs simulado) |
| 8 | `test_workflows.py` | 4 | Workflow producto, workflow informe, persistencia, agente desconocido falla |
| 9 | `test_approvals.py` | 3 | Crear, listar, aprobar/rechazar, no auto-aprobación |
| 10 | `test_webhooks.py` | 2 | Recepción, idempotencia, campos obligatorios, timestamp inválido |
| 11 | `test_http_integration.py` | 17 | Login, sin token, token inválido/expirado, roles, aislamiento, productos, aprobaciones, Ollama, webhooks |
| 12 | `test_agents_workflows_http.py` | 6 | Agents CRUD, isolation, Workflows CRUD, isolation |
| 13 | `test_agents_workflows_validation.py` | 5 | Research persistence, product analysis persistence, analytics persistence, workflow waiting approval, workflow retries/failure |

**Total: 63 pruebas**

## 3. Tipo de pruebas

- **Pruebas de integración HTTP:** 23 (test_http_integration.py + test_agents_workflows_http.py)
- **Pruebas de servicios/backend:** 37 (test_health, test_db, test_products, test_auth, test_ollama, test_delegation, test_agents, test_workflows, test_approvals, test_webhooks, test_agents_workflows_validation)
- **Pruebas de unidad:** 3 (test_auth servicio de token)

## 4. Base de datos de pruebas

- Motor: `sqlite+aiosqlite:///:memory:` (SQLite en memoria).
- Tablas creadas una vez por sesión de pruebas mediante `Base.metadata.create_all`.
- Cada prueba obtiene una sesión nueva con rollback al finalizar.
- **Nunca se escribe en `backend/nexus.db`.** Las pruebas pytest no alteran la base de datos de desarrollo.
- Nota: el servidor de uvicorn levantado manualmente para pruebas HTTP manuales sí usó `nexus.db`, pero las pruebas automatizadas no.

## 5. Cómo ejecutar

Desde `backend/`:

```
python -m pytest tests/ -o asyncio_mode=auto
```

## 6. Pruebas por categoría

| Categoría | Cantidad | Archivos |
|-----------|----------|----------|
| Autenticación y autorización | 10 | test_auth.py, test_http_integration.py |
| Salud y base de datos | 8 | test_health.py, test_db.py |
| Productos | 3 | test_products.py |
| Ollama / IA | 6 | test_ollama.py, test_http_integration.py |
| Delegación | 4 | test_delegation.py |
| Agentes | 8 | test_agents.py, test_agents_workflows_http.py, test_agents_workflows_validation.py |
| Workflows | 9 | test_workflows.py, test_agents_workflows_http.py, test_agents_workflows_validation.py |
| Aprobaciones | 6 | test_approvals.py, test_http_integration.py |
| Webhooks | 4 | test_webhooks.py, test_http_integration.py |
| Seguridad (SECRET_KEY) | 3 | test_auth.py |
| Aislamiento multi-organización | 4 | test_http_integration.py, test_agents_workflows_http.py |

## 7. Notas

- No se sumaron pruebas dos veces: cada prueba está en un solo archivo.
- Todas las pruebas usan base de datos aislada en memoria.
- Las pruebas de Ollama se omiten automáticamente si el servicio no está disponible.
- No se generó reporte de cobertura de código (no configurado en el proyecto).
