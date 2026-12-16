# NEXUS-CF-008 — Plan de Pruebas y Regresión

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** 11 — Pruebas de Regresión y Validación

---

## 1. Estrategia de Pruebas

### 1.1 Pirámide de Pruebas

```
                    ┌─────────────┐
                    │   E2E       │  ← 10-15 tests críticos (Playwright)
                    │  (Público)  │
                   ┌───────────────┐
                   │  Integración  │  ← 30-40 tests (API + DB + Auth)
                   │   (API)       │
                  ┌─────────────────┐
                  │    Unidad       │  ← 100+ tests (servicios, utils, crypto)
                  │  (Unitarios)    │
                 └───────────────────┘
```

### 1.2 Herramientas

| Nivel | Herramienta | Comando |
|-------|-------------|---------|
| Unitario | pytest + pytest-asyncio | `pytest backend/tests/unit -v` |
| Integración | pytest + httpx | `pytest backend/tests/integration -v` |
| E2E | Playwright | `npx playwright test` |
| Carga | k6 / vegeta | `k6 run load-test.js` |

---

## 2. Tests Unitarios (Backend)

### 2.1 Estructura
```
backend/tests/
├── unit/
│   ├── test_crypto.py          # Web Crypto JWT + hash
│   ├── test_database_d1.py     # D1 driver + SQLAlchemy adapter
│   ├── test_http_client.py     # fetch wrapper
│   ├── test_rate_limit_kv.py   # KV rate limiting
│   ├── test_ai_provider.py     # Workers AI wrapper
│   └── test_services/          # Servicios aislados
│       ├── test_auth_service.py
│       ├── test_payment_service.py
│       └── test_market_service.py
├── integration/
│   ├── test_auth_flow.py       # Login, register, demo, me
│   ├── test_payments_flow.py   # Cobros, transacciones, webhooks
│   ├── test_dashboard_flow.py  # Summary, KPIs
│   └── test_payments_pey.py    # Integración PEY real
└── conftest.py                 # Fixtures compartidas
```

### 2.2 Tests Críticos — Crypto

```python
# backend/tests/unit/test_crypto.py
import pytest
from backend.app.core.crypto import WebCryptoJWT, WebCryptoHash

class TestWebCryptoJWT:
    @pytest.fixture
    def jwt(self):
        return WebCryptoJWT("test-secret-key-32-chars-minimum!!")
    
    @pytest.mark.asyncio
    async def test_create_and_verify_token(self, jwt):
        payload = {"sub": "test@example.com", "role": "viewer", "is_demo": True}
        token = await jwt.create_token(payload, expires_delta=60)
        
        assert isinstance(token, str)
        assert token.count(".") == 2
        
        verified = await jwt.verify_token(token)
        assert verified is not None
        assert verified["sub"] == "test@example.com"
        assert verified["role"] == "viewer"
        assert verified["is_demo"] is True
    
    @pytest.mark.asyncio
    async def test_expired_token_rejected(self, jwt):
        payload = {"sub": "test@example.com"}
        token = await jwt.create_token(payload, expires_delta=-1)  # Ya expirado
        
        verified = await jwt.verify_token(token)
        assert verified is None
    
    @pytest.mark.asyncio
    async def test_invalid_signature_rejected(self, jwt):
        payload = {"sub": "test@example.com"}
        token = await jwt.create_token(payload)
        # Corromper firma
        parts = token.split(".")
        bad_token = f"{parts[0]}.{parts[1]}.invalidsignature"
        
        verified = await jwt.verify_token(bad_token)
        assert verified is None

class TestWebCryptoHash:
    @pytest.fixture
    def hasher(self):
        return WebCryptoHash()
    
    @pytest.mark.asyncio
    async def test_hash_and_verify_password(self, hasher):
        password = "TestPass123!@#"
        hashed = await hasher.hash_password(password)
        
        assert hashed.startswith("pbkdf2_sha256$")
        assert await hasher.verify_password(password, hashed) is True
        assert await hasher.verify_password("wrong", hashed) is False
    
    @pytest.mark.asyncio
    async def test_different_passwords_different_hashes(self, hasher):
        password = "TestPass123!"
        hash1 = await hasher.hash_password(password)
        hash2 = await hasher.hash_password(password)
        
        # Salts diferentes → hashes diferentes
        assert hash1 != hash2
        assert await hasher.verify_password(password, hash1)
        assert await hasher.verify_password(password, hash2)
```

### 2.2 Tests — D1 Database Adapter

```python
# backend/tests/unit/test_database_d1.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from backend.app.core.database_d1 import D1Dialect, D1AsyncEngine, D1SessionFactory

class TestD1Dialect:
    @pytest.fixture
    def mock_d1(self):
        d1 = MagicMock()
        d1.prepare = MagicMock(return_value=AsyncMock())
        return d1
    
    @pytest.mark.asyncio
    async def test_execute_query(self, mock_d1):
        mock_d1.prepare.return_value.bind.return_value.run = AsyncMock()
        
        dialect = D1Dialect(mock_d1)
        await dialect.execute("SELECT 1", ())
        
        mock_d1.prepare.assert_called_once_with("SELECT 1")
        mock_d1.prepare.return_value.bind.assert_called_once_with()
        mock_d1.prepare.return_value.bind.return_value.run.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_fetchall_returns_list(self, mock_d1):
        mock_result = MagicMock()
        mock_result.results = [{"id": 1, "name": "test"}]
        mock_d1.prepare.return_value.bind.return_value.all = AsyncMock(return_value=mock_result)
        
        dialect = D1Dialect(mock_d1)
        results = await dialect.fetchall("SELECT * FROM users")
        
        assert isinstance(results, list)
        assert len(results) == 1
        assert results[0]["name"] == "test"
```

### 2.3 Tests — Rate Limiting KV

```python
# backend/tests/unit/test_rate_limit_kv.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from backend.app.core.rate_limit_kv import KVRateLimiter

class TestKVRateLimiter:
    @pytest.fixture
    def mock_kv(self):
        kv = MagicMock()
        kv.get = AsyncMock()
        kv.put = AsyncMock()
        return kv
    
    @pytest.mark.asyncio
    async def test_allows_requests_under_limit(self, mock_kv):
        mock_kv.get.return_value = {"count": 0, "reset": 9999999999}
        
        limiter = KVRateLimiter(mock_kv)
        allowed = await limiter.check_limit("test-key", limit=5, window=60)
        
        assert allowed is True
        assert mock_kv.put.called
    
    @pytest.mark.asyncio
    async def test_blocks_requests_over_limit(self, mock_kv):
        mock_kv.get.return_value = {"count": 5, "reset": 9999999999}
        
        limiter = KVRateLimiter(mock_kv)
        allowed = await limiter.check_limit("test-key", limit=5, window=60)
        
        assert allowed is False
        assert not mock_kv.put.called
    
    @pytest.mark.asyncio
    async def test_resets_after_window(self, mock_kv):
        import time
        past = time.time() - 120
        mock_kv.get.return_value = {"count": 5, "reset": past}
        
        limiter = KVRateLimiter(mock_kv)
        allowed = await limiter.check_limit("test-key", limit=5, window=60)
        
        assert allowed is True
        # Debe haber reseteado el contador
        args = mock_kv.put.call_args[0]
        assert args[1]["count"] == 1
```

---

## 3. Tests de Integración (API + DB)

### 3.1 Fixtures Compartidas

```python
# backend/tests/conftest.py
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from backend.app.main import create_app

@pytest.fixture
def mock_d1():
    from unittest.mock import MagicMock
    from cloudflare import D1Database
    db = MagicMock(spec=D1Database)
    db.prepare = MagicMock(return_value=MagicMock())
    return db

@pytest.fixture
def mock_kv():
    from unittest.mock import MagicMock
    from cloudflare import KVNamespace
    kv = MagicMock(spec=KVNamespace)
    kv.get = MagicMock()
    kv.put = MagicMock()
    return kv

@pytest_asyncio.fixture
async def app(mock_d1, mock_kv):
    app = create_app(d1_database=mock_d1, rate_limit_kv=mock_kv, ai_binding=None)
    return app

@pytest_asyncio.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
```

### 3.2 Tests Auth Flow

```python
# backend/tests/integration/test_auth_flow.py
import pytest
import json

class TestAuthFlow:
    @pytest.mark.asyncio
    async def test_demo_login_returns_jwt(self, client):
        response = await client.post("/api/v1/auth/demo")
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        assert data["user"]["email"] == "demo@nexus.local"
        assert data["user"]["role"] == "viewer"
        assert data["is_demo"] is True
    
    @pytest.mark.asyncio
    async def test_register_and_login_flow(self, client):
        # Registro
        register_data = {
            "email": "test@example.com",
            "password": "TestPass123!",
            "full_name": "Test User",
            "workspace_slug": "test-workspace"
        }
        response = await client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 201
        
        user = response.json()
        assert user["email"] == "test@example.com"
        assert user["role"] == "admin"
        
        # Login
        login_response = await client.post(
            "/api/v1/auth/login",
            data={"username": "test@example.com", "password": "TestPass123!"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response.status_code == 200
        
        token = login_response.json()["access_token"]
        assert token is not None
        
        # Perfil con token
        me_response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert me_response.status_code == 200
        assert me_response.json()["email"] == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_demo_cannot_write(self, client):
        # Login demo
        demo_response = await client.post("/api/v1/auth/demo")
        token = demo_response.json()["access_token"]
        
        # Intentar crear cobro (escritura)
        cobro_data = {
            "amount": 1000,
            "currency": "MXN",
            "payment_method": "codi_push",
            "customer_email": "demo@test.com"
        }
        response = await client.post(
            "/api/v1/payments/cobros",
            json=cobro_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 403
        assert "demostración" in response.json()["detail"].lower()
```

### 3.2 Tests Payments Flow

```python
# backend/tests/integration/test_payments_flow.py
class TestPaymentsFlow:
    @pytest.mark.asyncio
    async def test_create_cobro_requires_auth(self, client):
        cobro_data = {
            "amount": 1000,
            "currency": "MXN",
            "payment_method": "codi_push",
            "customer_email": "test@test.com"
        }
        response = await client.post("/api/v1/payments/cobros", json=cobro_data)
        assert response.status_code == 401  # Sin auth
    
    @pytest.mark.asyncio
    async def test_create_cobro_real_user(self, client, auth_token):
        cobro_data = {
            "amount": 1000,
            "currency": "MXN",
            "payment_method": "codi_push",
            "customer_email": "customer@test.com"
        }
        response = await client.post(
            "/api/v1/payments/cobros",
            json=cobro_data,
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 201
        data = response.json()
        assert "reference" in data
        assert data["status"] == "pending"
    
    @pytest.mark.asyncio
    async def test_list_transactions(self, client, auth_token):
        response = await client.get(
            "/api/v1/payments/transactions",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
```

---

## 4. Tests E2E (Playwright)

### 4.1 Configuración

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: process.env.FRONTEND_URL || 'https://nexusecommerceia.ramrmac.workers.dev',
    trace: 'on-first-retry',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['iPhone 13'] } },
  ],
});
```

### 4.2 Tests Críticos E2E

```typescript
// e2e/auth.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Autenticación', () => {
  test('Login page loads correctly', async ({ page }) => {
    await page.goto('/login');
    await expect(page.locator('h1')).toContainText('NEXUS');
    await expect(page.locator('input[type="email"]')).toBeVisible();
    await expect(page.locator('input[type="password"]')).toBeVisible();
    await expect(page.locator('button:has-text("Explorar como invitado")')).toBeVisible();
  });

  test('Guest access works', async ({ page }) => {
    await page.goto('/login');
    await page.click('button:has-text("Explorar como invitado")');
    
    // Debe redirigir a dashboard
    await expect(page).toHaveURL(/\/dashboard/);
    
    // Verificar badge demo
    await expect(page.locator('text=MODO DEMO')).toBeVisible();
    
    // Verificar banner flotante
    await expect(page.locator('text=MODO DEMOSTRACIÓN')).toBeVisible();
    await expect(page.locator('button:has-text("Volver al login")')).toBeVisible();
  });

  test('Register new user', async ({ page }) => {
    await page.goto('/login');
    await page.click('button:has-text("Regístrate")');
    
    const email = `test_${Date.now()}@example.com`;
    await page.fill('input[name="email"]', email);
    await page.fill('input[name="password"]', 'TestPass123!');
    await page.fill('input[name="fullName"]', 'Test User');
    await page.fill('input[name="workspaceSlug"]', `test-${Date.now()}`);
    await page.click('button[type="submit"]');
    
    // Debe redirigir a dashboard
    await expect(page).toHaveURL(/\/dashboard/);
    
    // Verificar usuario logueado
    await expect(page.locator('text=Test User')).toBeVisible();
  });

  test('Login with existing user', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', 'demo@example.com');
    await page.fill('input[type="password"]', 'demo123');
    await page.click('button[type="submit"]');
    
    await expect(page).toHaveURL(/\/dashboard/);
  });
});

test.describe('Módulos Principales', () => {
  test.beforeEach(async ({ page }) => {
    // Login como demo
    await page.goto('/login');
    await page.click('button:has-text("Explorar como invitado")');
    await expect(page).toHaveURL(/\/dashboard/);
  });

  test('Dashboard loads with KPIs', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('Dashboard');
    // Verificar KPIs cargan
    await expect(page.locator('text=Total Ventas')).toBeVisible();
  });

  test('Products page loads', async ({ page }) => {
    await page.click('a[href="/products"]');
    await expect(page).toHaveURL(/\/products/);
    await expect(page.locator('table')).toBeVisible();
  });

  test('Payments page loads', async ({ page }) => {
    await page.click('a[href="/payments"]');
    await expect(page).toHaveURL(/\/payments/);
    await expect(page.locator('text=Historial de transacciones')).toBeVisible();
  });

  test('Demo mode blocks write operations', async ({ page }) => {
    await page.click('a[href="/payments"]');
    await page.click('button:has-text("Crear solicitud de cobro")');
    
    // Llenar formulario
    await page.fill('input[name="amount"]', '1000');
    await page.fill('input[name="customerEmail"]', 'test@test.com');
    await page.click('button[type="submit"]');
    
    // Debe mostrar error
    await expect(page.locator('text=demostración')).toBeVisible();
  });

  test('Logout from demo returns to login', async ({ page }) => {
    await page.click('button:has-text("Volver al login")');
    await expect(page).toHaveURL(/\/login/);
  });
});
```

---

## 5. Tests de Carga (k6)

```javascript
// load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 10 },  // Ramp up
    { duration: '1m', target: 50 },   // Stay at 50 users
    { duration: '30s', target: 0 },   // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],  // 95% < 500ms
    http_req_failed: ['rate<0.01'],    // <1% errors
  },
};

const BASE_URL = 'https://nexusecommerceia.ramrmac.workers.dev';

export default function () {
  // Health check
  const health = http.get(`${BASE_URL}/health`);
  check(health, { 'health status 200': (r) => r.status === 200 });
  
  // Demo login
  const login = http.post(`${BASE_URL}/api/v1/auth/demo`, null, {
    headers: { 'Content-Type': 'application/json' },
  });
  check(login, { 'demo login 200': (r) => r.status === 200 });
  
  // Dashboard con token demo
  if (login.status === 200) {
    const token = login.json('access_token');
    const dashboard = http.get(`${BASE_URL}/api/v1/dashboard/summary?range=7d`, {
      headers: { 'Authorization': `Bearer ${token}` },
    });
    check(dashboard, { 'dashboard 200': (r) => r.status === 200 });
  }
  
  sleep(1);
}
```

---

## 6. Matriz de Cobertura por Módulo

| Módulo | Unitarios | Integración | E2E | Carga | Total |
|--------|-----------|-------------|-----|-------|-------|
| Auth | 8 | 6 | 4 | 2 | 20 |
| Dashboard | 3 | 2 | 1 | 1 | 6 |
| Payments | 5 | 4 | 3 | 2 | 14 |
| Products | 3 | 2 | 1 | 1 | 7 |
| Sales/Leads | 4 | 3 | 2 | 1 | 10 |
| Workflows | 4 | 3 | 2 | 1 | 10 |
| Analytics | 3 | 2 | 1 | 1 | 7 |
| Agents/AI | 4 | 2 | 1 | 1 | 8 |
| Conversations | 3 | 2 | 1 | 1 | 7 |
| **Core (Crypto, DB, HTTP, RateLimit)** | **20** | **5** | **0** | **2** | **27** |
| **TOTAL** | **57** | **31** | **15** | **12** | **116** |

---

## 7. CI/CD Pipeline de Tests

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r backend/requirements.txt
      - run: pytest backend/tests/unit -v --cov=backend/app --cov-report=xml
      - uses: codecov/codecov-action@v3

  integration-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -r backend/requirements.txt
      - run: pytest backend/tests/integration -v

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: npm ci
      - run: VITE_API_BASE_URL=/api/v1 npm run build
      - uses: cloudflare/wrangler-action@v3
        with:
          apiToken: ${{ secrets.CF_API_TOKEN }}
          accountId: ${{ secrets.CF_ACCOUNT_ID }}
          environment: preview
      - run: npx playwright install --with-deps chromium
      - run: npx playwright test
        env:
          FRONTEND_URL: https://nexus-preview.workers.dev

  load-test:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: grafana/k6-action@v0.2.0
        with:
          filename: load-test.js
          env: FRONTEND_URL=https://nexusecommerceia.ramrmac.workers.dev
```

---

## 7. Criterios de Aceptación por Fase

| Fase | Tests Requeridos | Cobertura Mínima | Criterio Go/No-Go |
|------|------------------|------------------|-------------------|
| **B - Prototipo** | Unit (crypto, db, http) + Health E2E | 60% | Health 200, Demo login 200, Frontend carga |
| **C - Persistencia** | Unit + Integration (CRUD) | 70% | CRUD usuario/transacción funciona |
| **D - Funcional** | Todos unit + integración + E2E auth | 80% | Todos módulos navegan, demo bloquea writes |
| **E - Deploy** | Todos + Load test | 85% | Load test pasa, 0 errores críticos |
| **F - Validación** | Todo suite completo | 90% | **VALIDACION_PUBLICA_COMPLETA** |

---

## 8. Evidencias Requeridas por Fase

| Fase | Evidencia | Formato |
|------|-----------|---------|
| B | Health check + Demo login + Frontend load | Capturas curl + screenshots |
| C | CRUD operaciones + persistencia tras restart | Logs + video |
| D | Navegación módulos + demo bloqueos | Screenshots + logs |
| E | Deploy logs + preview URL | GitHub Actions logs |
| F | Test report completo + load test results | HTML reports + k6 output |

---

## 9. Clasificación

**PLAN_PRUEBAS_DEFINIDO**

> Suite completa definida: 116 tests distribuidos en unitarios, integración, E2E y carga.
> Pipeline CI/CD configurado con gates por fase.
> Criterios de aceptación medibles por fase.