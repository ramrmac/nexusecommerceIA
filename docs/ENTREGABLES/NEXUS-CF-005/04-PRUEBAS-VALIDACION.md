# NEXUS-CF-005 — Fase 7, 8: Pruebas Reales y Validación de Funciones

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Matriz de Pruebas de Infraestructura

| ID | Prueba | Descripción | Criterio de Aceptación | Estado |
|----|--------|-------------|------------------------|--------|
| INF-01 | Contenedores arrancan | `docker-compose up -d` completa sin errores | Todos los servicios `healthy` | ⬜ |
| INF-02 | Comunicación interna | Frontend → Backend → DB | Request llega a backend, query a DB | ⬜ |
| INF-03 | PostgreSQL persiste | Reiniciar `db` → datos intactos | Tablas y datos conservados | ⬜ |
| INF-04 | Health checks | `GET /health`, `/health/ready`, `/health/live` | 200 OK con JSON válido | ⬜ |
| INF-05 | Puertos internos | No expuestos externamente | Solo 80/443 (Caddy) o 8080 (dev) | ⬜ |
| INF-06 | Logs estructurados | JSON en stdout | Parseable, sin secretos | ⬜ |
| INF-07 | Resource limits | Memory/CPU respetados | No OOM kills | ⬜ |
| INF-08 | Restart policy | Fallo container → auto-restart | Recuperación < 30s | ⬜ |

---

## 2. Matriz de Pruebas API

| ID | Endpoint | Método | Descripción | Criterio de Aceptación | Estado |
|----|----------|--------|-------------|------------------------|--------|
| API-01 | `/health` | GET | Basic health | 200, `{status: "healthy"}` | ⬜ |
| API-02 | `/health/ready` | GET | Readiness | 200 si DB ok, 503 si no | ⬜ |
| API-03 | `/health/live` | GET | Liveness | 200, `{alive: true}` | ⬜ |
| API-04 | `/health/db` | GET | DB connectivity | 200 si connected | ⬜ |
| API-05 | `/health/ollama` | GET | Ollama status | 200, available boolean | ⬜ |
| API-06 | `/api/v1/auth/login` | POST | Login OAuth2 form | 200 + `access_token` JWT | ⬜ |
| API-07 | `/api/v1/auth/register` | POST | Registro usuario + workspace | 201 + UserResponse | ⬜ |
| API-08 | `/api/v1/auth/me` | GET | Perfil con JWT | 200 + UserResponse | ⬜ |
| API-09 | `/api/v1/auth/me` | GET | Sin token | 401 Unauthorized | ⬜ |
| API-10 | `/api/v1/auth/me` | GET | Token inválido | 401 Unauthorized | ⬜ |
| API-11 | `/api/v1/dashboard/summary` | GET | Dashboard data | 200 + DashboardSummary | ⬜ |
| API-12 | `/api/v1/market/niches` | GET | Market intelligence | 200 + PaginatedResponse | ⬜ |
| API-13 | `/api/v1/products` | GET | Productos afiliados | 200 + PaginatedResponse | ⬜ |
| API-14 | `/api/v1/sales/leads` | GET | Pipeline leads | 200 + PaginatedResponse | ⬜ |
| API-15 | `/api/v1/workflows` | GET | Workflows list | 200 + PaginatedResponse | ⬜ |
| API-16 | `/api/v1/analytics/overview` | POST | Analytics overview | 200 + AnalyticsOverview | ⬜ |
| API-17 | `/api/v1/payments/transactions` | GET | Transacciones Pey/CoDi | 200 + CobroListResponse | ⬜ |
| API-18 | `/api/v1/agents` | GET | Agentes IA | 200 + Agent[] | ⬜ |
| API-19 | Error 404 | GET | Ruta inexistente | 404 JSON error | ⬜ |
| API-20 | Error 500 | GET | Excepción no controlada | 500 JSON error (no stack en prod) | ⬜ |

---

## 3. Matriz de Pruebas Frontend Público

| ID | Prueba | Descripción | Criterio de Aceptación | Estado |
|----|--------|-------------|------------------------|--------|
| FE-01 | Carga inicial | `https://nexusecommerceia.ramrmac.workers.dev` | 200, HTML + JS + CSS cargan | ⬜ |
| FE-02 | Login page | `/login` renderiza | Formulario visible, sin errores console | ⬜ |
| FE-03 | Login válido | Credenciales correctas | Redirect a `/dashboard`, JWT en localStorage | ⬜ |
| FE-04 | Login inválido | Credenciales incorrectas | Error message mostrado, no redirect | ⬜ |
| FE-05 | Registro nuevo | Email nuevo, datos válidos | Usuario creado, auto-login, redirect dashboard | ⬜ |
| FE-06 | Registro duplicado | Email existente | Error "correo ya registrado" | ⬜ |
| FE-06 | Dashboard carga | `/dashboard` autenticado | KPIs, gráficos, datos reales | ⬜ |
| FE-07 | Navegación SPA | Links internos | Sin recarga completa, routing correcto | ⬜ |
| FE-08 | Logout | Botón logout | Limpia localStorage, redirect `/login` | ⬜ |
| FE-09 | Persistencia sesión | Recargar `/dashboard` | Mantiene sesión (JWT válido) | ⬜ |
| FE-10 | Expiración token | Token > 30 min | Redirect a `/login` automático | ⬜ |
| FE-11 | Products page | `/products` | Tabla con datos, paginación | ⬜ |
| FE-12 | Research page | `/research` | Nichos, análisis | ⬜ |
| FE-13 | Campaigns page | `/campaigns` | Campañas, landing pages | ⬜ |
| FE-14 | Leads page | `/leads` | Pipeline, leads | ⬜ |
| FE-15 | Workflows page | `/workflows` | Lista, ejecución | ⬜ |
| FE-16 | Analytics page | `/analytics` | Gráficos, funnel, breakdown | ⬜ |
| FE-17 | Payments page | `/payments` | Transacciones, crear cobro | ⬜ |
| FE-18 | Settings page | `/settings` | Configuración usuario | ⬜ |
| FE-19 | Responsive | Mobile/Tablet/Desktop | Layout correcto en todos | ⬜ |
| FE-20 | Console errors | DevTools Console | 0 errores JS, 0 warnings críticos | ⬜ |
| FE-21 | Network tab | Verificar requests | Todas a `/api/v1/*`, 0 a localhost | ⬜ |
| FE-22 | CORS headers | Response headers | `Access-Control-Allow-Origin` correcto | ⬜ |
| FE-23 | HTTPS | Candado navegador | Certificado válido, TLS 1.2+ | ⬜ |

---

## 4. Matriz de Pruebas de Seguridad

| ID | Prueba | Descripción | Criterio de Aceptación | Estado |
|----|--------|-------------|------------------------|--------|
| SEC-01 | SECRET_KEY no default | Verificar en Railway | ≠ `dev-secret-key-change-in-production` | ⬜ |
| SEC-02 | CORS restrictivo | `CORS_ORIGINS` | Solo `https://nexusecommerceia.ramrmac.workers.dev` | ⬜ |
| SEC-03 | HTTPS obligatorio | Navegador + curl | Todas las requests HTTPS | ⬜ |
| SEC-04 | No localhost en prod | Build + runtime | 0 referencias a localhost:8000 | ⬜ |
| SEC-05 | Headers seguridad | `X-Frame-Options`, `CSP`, etc. | Presentes en responses | ⬜ |
| SEC-06 | Rate limiting auth | 5 req/min login | 429 tras 5 intentos | ⬜ |
| SEC-07 | JWT válido | Decodificar token | `exp` futuro, `sub` = email | ⬜ |
| SEC-08 | Password hashing | bcrypt cost ≥ 12 | `passlib` default verificado | ⬜ |
| SEC-09 | SQL injection | Intentar inyección | Bloqueado / parameterized query | ⬜ |
| SEC-10 | Secrets en logs | Revisar logs Railway | 0 passwords, tokens, keys | ⬜ |
| SEC-11 | DB no expuesta | Puerto 5432 | Solo interno (Railway private) | ⬜ |
| SEC-12 | Ollama no expuesto | Puerto 11434 | Solo interno / desactivado | ⬜ |

---

## 5. Clasificación de Módulos (Fase 8)

| Módulo | Clasificación | Justificación | Limitaciones |
|--------|---------------|---------------|--------------|
| **Auth (Login/Register/Me)** | OPERATIVO_REAL | JWT completo, DB real, validación servidor | Sin refresh token |
| **Dashboard Summary** | OPERATIVO_REAL | Datos reales de DB | Métricas básicas |
| **Market Intelligence** | OPERATIVO_CON_LIMITACIONES | Endpoints reales, datos mock | AWIN/Amazon APIs no configuradas |
| **Products/Affiliates** | OPERATIVO_CON_LIMITACIONES | CRUD real, redes mock | Redes afiliadas simuladas |
| **Pipeline/Leads** | OPERATIVO_REAL | CRUD completo, stages, asignación | - |
| **Campaigns/Landing** | OPERATIVO_REAL | CRUD completo | - |
| **Workflows/Agents** | OPERATIVO_CON_LIMITACIONES | Definición real, ejecución mock | Ollama opcional/desactivado |
| **Conversations/Chat** | OPERATIVO_CON_LIMITACIONES | Estructura real, WhatsApp mock | WhatsApp/Ollama no configurados |
| **Payments Pey/CoDi** | OPERATIVO_CON_LIMITACIONES | Endpoints reales, sandbox | Webhooks requieren URL pública |
| **Analytics/Reports** | OPERATIVO_REAL | Agregaciones DB reales | Export PDF/Excel mock |
| **Webhooks** | OPERATIVO_REAL | Infraestructura lista | Requiere URL pública accesible |

### Definiciones de Clasificación

| Clasificación | Significado |
|---------------|-------------|
| **OPERATIVO_REAL** | Funcionalidad completa con datos reales, sin dependencias externas no configuradas |
| **OPERATIVO_CON_LIMITACIONES** | Core funcional, pero algunas features requieren servicios externos (APIs, IA, webhooks) |
| **SIMULADO** | Solo mock data, backend no implementado |
| **NO_DISPONIBLE** | No implementado en backend ni frontend |

---

## 6. Pruebas Específicas de Pagos (Pey/CoDi)

| ID | Prueba | Descripción | Esperado |
|----|--------|-------------|----------|
| PAY-01 | Crear cobro CoDi | POST `/payments/cobros` con `payment_method=codi_push` | 201 + `payment_url` + `reference` |
| PAY-02 | Crear cobro Payment Link | POST `/payments/cobros` con `payment_method=payment_link` | 201 + `payment_url` |
| PAY-03 | Listar transacciones | GET `/payments/transactions` | 200 + array CobroResponse |
| PAY-04 | Detalle cobro | GET `/payments/cobros/{reference}` | 200 + CobroResponse |
| PAY-05 | Webhook Pey simulado | POST `/payments/webhooks/pey` | 200 + procesado |
| PAY-06 | Conciliación | GET `/payments/reconciliations` | 200 + array |
| PAY-07 | Estados correctos | Verificar `status`: `pending`/`confirmed`/`failed` | No `completed` (inválido) |
| PAY-08 | isSimulated | Transacciones sandbox tienen `isSimulated=true` | Boolean correcto |
| PAY-09 | No pagos reales | Verificar `PEY_SANDBOX=false` solo con credenciales reales | No activar en demo |

---

## 7. Scripts de Prueba Automatizada

### 7.1 `test_api.sh` - Pruebas API Básicas

```bash
#!/bin/bash
# test_api.sh - Ejecutar contra URL base del backend
# Uso: ./test_api.sh https://nexus-api.up.railway.app

BASE_URL="${1:-http://localhost:8000}"
API_URL="${BASE_URL}/api/v1"

echo "🧪 Testing API at ${API_URL}"
echo "================================"

# Health checks
echo "📋 Health checks..."
curl -sf "${BASE_URL}/health" | jq . || echo "❌ /health failed"
curl -sf "${BASE_URL}/health/ready" | jq . || echo "❌ /health/ready failed"
curl -sf "${BASE_URL}/health/live" | jq . || echo "❌ /health/live failed"

# Auth flow
echo ""
echo "🔐 Auth flow..."
REGISTER_EMAIL="test_$(date +%s)@example.com"
REGISTER_PASSWORD="TestPass123!"

REGISTER_RESPONSE=$(curl -sf -X POST "${API_URL}/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"${REGISTER_EMAIL}\",\"password\":\"${REGISTER_PASSWORD}\",\"full_name\":\"Test User\"}" | jq .)

echo "Register: $(echo $REGISTER_RESPONSE | jq -r '.email // "FAILED"')"

LOGIN_RESPONSE=$(curl -sf -X POST "${API_URL}/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=${REGISTER_EMAIL}&password=${REGISTER_PASSWORD}" | jq .)

TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.access_token // empty')
echo "Login: $(echo $LOGIN_RESPONSE | jq -r '.access_token // "FAILED" | .[0:20]')"

if [ -n "$TOKEN" ]; then
  echo ""
  echo "👤 Authenticated requests..."
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/auth/me" | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/dashboard/summary?range=7d" | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/products?page=1&page_size=5" | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/sales/leads?page=1&page_size=5" | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/workflows?page=1&page_size=5" | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/analytics/overview" \
    -X POST -H "Content-Type: application/json" -d '{"date_from":"2024-01-01","date_to":"2024-12-31"}' | jq .
  curl -sf -H "Authorization: Bearer ${TOKEN}" "${API_URL}/payments/transactions?page=1&page_size=5" | jq .
else
  echo "❌ No token obtained, skipping authenticated tests"
fi

echo ""
echo "✅ Tests completed"
```

### 7.2 `test_frontend.sh` - Pruebas Frontend (Playwright)

```typescript
// test_frontend.spec.ts - Playwright
import { test, expect } from '@playwright/test';

const FRONTEND_URL = process.env.FRONTEND_URL || 'https://nexusecommerceia.ramrmac.workers.dev';

test.describe('Nexus Frontend E2E', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto(`${FRONTEND_URL}/login`);
  });

  test('Login page loads', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('NEXUS');
    await expect(page.locator('input[type="email"]')).toBeVisible();
    await expect(page.locator('input[type="password"]')).toBeVisible();
  });

  test('Register new user', async ({ page }) => {
    await page.click('button:has-text("Regístrate")');
    await expect(page.locator('input[name="fullName"]')).toBeVisible();
    
    const email = `test_${Date.now()}@example.com`;
    await page.fill('input[name="email"]', email);
    await page.fill('input[name="password"]', 'TestPass123!');
    await page.fill('input[name="fullName"]', 'Test User');
    await page.fill('input[name="workspaceSlug"]', `test-${Date.now()}`);
    await page.click('button[type="submit"]');
    
    // Wait for redirect to dashboard
    await expect(page).toHaveURL(`${FRONTEND_URL}/dashboard`);
    await expect(page.locator('h1')).toContainText('Dashboard');
  });

  test('Login with existing user', async ({ page }) => {
    // Requires pre-created user
    await page.fill('input[type="email"]', 'demo@example.com');
    await page.fill('input[type="password"]', 'demo123');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL(`${FRONTEND_URL}/dashboard`);
  });

  test('Navigation works', async ({ page }) => {
    // Login first
    await page.fill('input[type="email"]', 'demo@example.com');
    await page.fill('input[type="password"]', 'demo123');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL(`${FRONTEND_URL}/dashboard`);
    
    // Navigate
    await page.click('a[href="/products"]');
    await expect(page).toHaveURL(`${FRONTEND_URL}/products`);
    await expect(page.locator('table')).toBeVisible();
    
    await page.click('a[href="/analytics"]');
    await expect(page).toHaveURL(`${FRONTEND_URL}/analytics`);
  });

  test('No localhost requests', async ({ page }) => {
    const requests: string[] = [];
    page.on('request', req => requests.push(req.url()));
    
    await page.fill('input[type="email"]', 'demo@example.com');
    await page.fill('input[type="password"]', 'demo123');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL(`${FRONTEND_URL}/dashboard`);
    
    const localhostRequests = requests.filter(url => url.includes('localhost'));
    expect(localhostRequests).toHaveLength(0);
  });
});
```

---

## 8. Criterios de Aceptación Final (Go/No-Go)

### ✅ GO - Despliegue Aprobado

| Área | Todos deben pasar |
|------|-------------------|
| **Infraestructura** | INF-01 a INF-08 |
| **API Core** | API-01 a API-10 (Auth + Health) |
| **API Módulos** | API-11 a API-18 (al menos 80%) |
| **Frontend Público** | FE-01 a FE-10 (Auth + Dashboard) |
| **Frontend Módulos** | FE-11 a FE-18 (al menos 70%) |
| **Seguridad** | SEC-01 a SEC-08 (críticos) |
| **Pagos** | PAY-01 a PAY-04 (básico) |

### ❌ NO-GO - Bloqueadores

| Bloqueador | Acción |
|------------|--------|
| Login falla en producción | Revisar CORS, JWT, DB |
| Registro falla | Revisar validaciones, DB unique constraints |
| Dashboard vacío | Verificar auth middleware, DB seed |
| Requests a localhost | Corregir `VITE_API_BASE_URL`, proxy |
| CORS errors | Verificar `CORS_ORIGINS`, Worker headers |
| HTTPS inválido | Revisar certificado Cloudflare/Railway |
| Secrets en logs | Revisar configuración logging |

---

## 9. Evidencias Requeridas para Entrega

| Evidencia | Formato | Ubicación |
|-----------|---------|-----------|
| Health checks OK | Captura JSON | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| Login exitoso | Captura Network tab | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| Dashboard con datos | Captura pantalla | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| Network tab sin localhost | Captura DevTools | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| CORS headers correctos | Captura Response headers | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| HTTPS válido | Captura certificado | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| Railway deploy logs | Logs deploy | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |
| Cloudflare Pages deploy | Logs deploy | `docs/ENTREGABLES/NEXUS-CF-005/evidencias/` |

---

## 10. Checklist de Entrega Final

- [ ] Todos los contenedores healthy en Railway
- [ ] PostgreSQL persistente verificado
- [ ] Frontend accesible en `https://nexusecommerceia.ramrmac.workers.dev`
- [ ] Login/Registro funcionan desde URL pública
- [ ] Dashboard carga datos reales
- [ ] Módulos principales navegan y cargan
- [ ] 0 requests a localhost en Network tab
- [ ] CORS configurado correctamente
- [ ] HTTPS válido en frontend y backend
- [ ] SECRET_KEY seguro configurado
- [ ] Rate limiting en auth endpoints
- [ ] Logs sin secretos
- [ ] Documentación actualizada
- [ ] Evidencias capturadas y archivadas

---