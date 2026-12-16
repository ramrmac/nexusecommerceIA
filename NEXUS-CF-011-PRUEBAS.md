# NEXUS-CF-011-PRUEBAS

> Pruebas obligatorias locales y remotas antes de publicación.

---

## 1. Prerequisitos Locales

```bash
# Instalar uv (gestor paquetes rápido)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar pywrangler
uv pip install pywrangler

# Verificar versiones
python --version  # 3.11+
pywrangler --version
```

---

## 2. Resolución de Dependencias

```bash
# En raíz del proyecto
uv pip sync pyproject.toml
# O si usando requirements.txt corregido:
uv pip install -r requirements.txt
```

**Verificar**: No hay conflictos de versiones (fastapi/starlette/pydantic).

---

## 3. Build Local con pywrangler

```bash
# Empaquetar Worker Python + assets
pywrangler build --config wrangler.toml

# Verificar output
ls -la .pywrangler/
# Debe contener: worker.js, assets/, python packages
```

**Errores comunes**:
- `starlette` version conflict → revisar `NEXUS-CF-011-DEPENDENCIAS.md`
- `ModuleNotFoundError` → dependencia falta en `pyproject.toml`
- `pywrangler` no encuentra entrypoint → verificar `main = "workers_entry.py"`

---

## 4. Verificación de Importación FastAPI

```bash
# Test rápido de importación
python -c "
from workers_entry import Default
from backend.app.main import create_app
print('✅ Importación OK')
print(f'Default: {Default}')
print(f'create_app: {create_app}')
"
```

**Debe imprimir** sin errores de importación.

---

## 5. Verificación Entrypoint ASGI

```bash
# Verificar que asgi.entrypoint funciona
python -c "
from workers import asgi
from backend.app.main import create_app
app = create_app()
handler = asgi.entrypoint(app)
print(f'✅ ASGI entrypoint: {handler}')
print(f'Type: {type(handler)}')
"
```

---

## 6. Verificación Binding D1 (Local - Mock)

Como D1 real no está disponible localmente, testear con mock:

```python
# test_d1_binding.py
import asyncio
from unittest.mock import MagicMock, AsyncMock

# Mock D1Database
class MockD1Database:
    def prepare(self, query):
        stmt = MagicMock()
        stmt.bind = MagicMock(return_value=stmt)
        stmt.run = AsyncMock(return_value=MagicMock(success=True))
        stmt.all = AsyncMock(return_value=MagicMock(results=[]))
        stmt.first = AsyncMock(return_value=None)
        return stmt
    
    def exec(self, query):
        return AsyncMock(return_value=MagicMock(success=True))()
    
    def batch(self, statements):
        return AsyncMock(return_value=[])()

async def test():
    from backend.app.core.database_d1 import init_db_d1, get_db_d1
    from backend.app.main import create_app
    
    mock_db = MockD1Database()
    await init_db_d1(mock_db)
    
    app = create_app(d1_database=mock_db)
    
    # Test get_db_d1 dependency
    async for session in get_db_d1():
        print(f"✅ Session: {type(session)}")
        break
    
    print("✅ D1 binding mock test passed")

asyncio.run(test())
```

---

## 7. Consultas a Tablas (Remoto - D1 Real)

```bash
# Tras deploy a preview/staging
wrangler d1 execute nexus-db-test --remote --command="SELECT * FROM users LIMIT 5;"
wrangler d1 execute nexus-db-test --remote --command="SELECT * FROM workspaces LIMIT 5;"
wrangler d1 execute nexus-db-test --remote --command="SELECT * FROM transactions LIMIT 5;"
```

---

## 8. Escritura y Lectura Controladas (Remoto)

```bash
# INSERT test
wrangler d1 execute nexus-db-test --remote --command="
INSERT INTO users (id, email, hashed_password, full_name, role, status, permissions, email_verified, created_at, updated_at, is_deleted)
VALUES (x'deadbeefdeadbeefdeadbeefdeadbeef', 'test@example.com', 'hash', 'Test User', 'operator', 'active', '[]', 1, datetime('now'), datetime('now'), 0);
"

# SELECT test
wrangler d1 execute nexus-db-test --remote --command="SELECT * FROM users WHERE email='test@example.com';"

# DELETE cleanup
wrangler d1 execute nexus-db-test --remote --command="DELETE FROM users WHERE email='test@example.com';"
```

---

## 9. Health Checks (Remoto)

```bash
# Health general
curl https://nexusecommerceia.ramrmac.workers.dev/health

# Health DB
curl https://nexusecommerceia.ramrmac.workers.dev/health/db
```

**Respuestas esperadas**:
```json
// /health
{"status": "healthy", "app": "Nexus Affiliate Commerce AI", "version": "0.1.0", "environment": "production"}

// /health/db
{"status": "healthy", "database": "connected"}
```

---

## 10. Frontend + Assets (Remoto)

```bash
# Root - debe servir index.html (SPA)
curl -I https://nexusecommerceia.ramrmac.workers.dev/

# Assets JS/CSS
curl -I https://nexusecommerceia.ramrmac.workers.dev/assets/index-*.js
curl -I https://nexusecommerceia.ramrmac.workers.dev/assets/index-*.css

# Favicon
curl -I https://nexusecommerceia.ramrmac.workers.dev/favicon.svg
```

**Headers esperados**: `Content-Type: text/html`, `Content-Type: application/javascript`, `Content-Type: text/css`, `200 OK`.

---

## 11. Rutas SPA (Remoto)

```bash
# Rutas frontend (deben servir index.html, no 404)
curl -s -o /dev/null -w "%{http_code}" https://nexusecommerceia.ramrmac.workers.dev/login
curl -s -o /dev/null -w "%{http_code}" https://nexusecommerceia.ramrmac.workers.dev/dashboard
curl -s -o /dev/null -w "%{http_code}" https://nexusecommerceia.ramrmac.workers.dev/products
curl -s -o /dev/null -w "%{http_code}" https://nexusecommerceia.ramrmac.workers.dev/campaigns
```

**Todos deben retornar `200`** (SPA fallback funciona).

---

## 12. API Endpoints - Autenticación (Remoto)

```bash
# Registro
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@nexus.local","password":"TestPass123!","full_name":"Test User"}'

# Login
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test@nexus.local","password":"TestPass123!"}'

# Usuario actual (con token)
TOKEN="<access_token_del_login>"
curl -H "Authorization: Bearer $TOKEN" https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/me
```

---

## 13. Modo Invitado (Remoto)

```bash
# Demo login (si implementado)
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/auth/demo-login \
  -H "Content-Type: application/json" \
  -d '{}'

# Verificar token demo tiene is_demo=true
```

---

## 14. Aislamiento entre Workspaces (Remoto)

```bash
# Crear workspace A y B
# Login user A → crear recursos
# Login user B → verificar NO ve recursos de A

# Test: transacciones aisladas
curl -H "Authorization: Bearer $TOKEN_A" https://nexusecommerceia.ramrmac.workers.dev/api/v1/sales/transactions
curl -H "Authorization: Bearer $TOKEN_B" https://nexusecommerceia.ramrmac.workers.dev/api/v1/sales/transactions
# Deben retornar conjuntos disjuntos
```

---

## 15. Persistencia entre Requests (Remoto)

```bash
# 1. Crear recurso
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Campaign"}' \
  https://nexusecommerceia.ramrmac.workers.dev/api/v1/sales/campaigns

# 2. Leer recurso (nueva request)
curl -H "Authorization: Bearer $TOKEN" \
  https://nexusecommerceia.ramrmac.workers.dev/api/v1/sales/campaigns

# 3. Verificar que persiste tras reinicio Worker (nuevo deploy o espera cold start)
# Repetir GET tras 2-3 minutos
```

---

## 16. Webhooks (Remoto - Solo Validación Estructura)

```bash
# Endpoint webhook Pey
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/payments/webhooks/pey \
  -H "Content-Type: application/json" \
  -H "X-Pey-Signature: test" \
  -d '{"event":"payment.confirmed","data":{"reference":"TEST-123"}}'

# Debe responder 200/202 (no 500)
```

**NO enviar webhooks reales de Pey sin autorización**.

---

## 17. Checklist de Pruebas Obligatorias

| # | Prueba | Estado | Notas |
|---|--------|--------|-------|
| 1 | `uv pip sync` sin conflictos | ⬜ | |
| 2 | `pywrangler build` exitoso | ⬜ | |
| 3 | Importación `workers_entry.py` OK | ⬜ | |
| 4 | `asgi.entrypoint(app)` crea handler | ⬜ | |
| 5 | D1 binding mock test pasa | ⬜ | Local |
| 6 | `/health` responde 200 | ⬜ | Remoto |
| 7 | `/health/db` responde connected | ⬜ | Remoto |
| 8 | Frontend root carga (200) | ⬜ | Remoto |
| 9 | Assets JS/CSS cargan (200) | ⬜ | Remoto |
| 10 | Rutas SPA `/login`, `/dashboard` → 200 | ⬜ | Remoto |
| 11 | Registro usuario funciona | ⬜ | Remoto |
| 12 | Login devuelve JWT válido | ⬜ | Remoto |
| 13 | `/auth/me` con token funciona | ⬜ | Remoto |
| 14 | Modo invitado/demo funciona | ⬜ | Remoto |
| 15 | Aislamiento workspaces verificado | ⬜ | Remoto |
| 16 | Persistencia tras cold start | ⬜ | Remoto |
| 17 | Webhook endpoint responde 2xx | ⬜ | Remoto |

**Solo proceder a deploy de producción si TODAS están ✅**.

---

## 18. Pruebas NO Realizadas (Requieren Autorización)

- [ ] Pagos reales con Pey/CoDi
- [ ] Webhooks reales de Pey
- [ ] Transacciones monetarias
- [ ] Envío de WhatsApp/emails reales
- [ ] Llamadas a APIs afiliados (Awin, Amazon)

---

## 19. Comandos de Debug Útiles

```bash
# Ver logs en tiempo real
wrangler tail nexuscommerceia --format=pretty

# Ver bindings activos
wrangler d1 execute nexus-db --remote --command="SELECT 1;"
wrangler kv key list --binding=RATE_LIMIT_KV

# Test local con wrangler dev (requiere login)
wrangler dev --config wrangler.toml
```