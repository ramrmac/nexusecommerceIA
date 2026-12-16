# NEXUS-CF-011-PRUEBAS

## 1. Prueba A: SDK Cloudflare Python Workers

### Objetivo
Confirmar que `workers-py` y `workers-runtime-sdk` están disponibles y exportan `workers.asgi`.

### Comandos
```bash
# Verificar versiones instaladas
uv run python -c "
import workers
import workers.runtime
print('workers-py version:', workers.__version__)
print('workers-runtime-sdk version:', workers.runtime.__version__)
"

# Verificar workers.asgi
uv run python -c "
from workers import asgi
print('workers.asgi disponible:', hasattr(asgi, 'entrypoint'))
print('entrypoint:', asgi.entrypoint)
"

# Verificar bindings types
uv run python -c "
from workers.kv import KVNamespace
from workers.d1 import D1Database
from workers.ai import Ai
print('KVNamespace:', KVNamespace)
print('D1Database:', D1Database)
print('Ai:', Ai)
"
```

### Criterios de éxito
- ✅ `workers.__version__ >= "1.90"`
- ✅ `from workers import asgi` sin error
- ✅ `asgi.entrypoint` es callable
- ✅ Tipos KV, D1, AI disponibles

---

## 2. Prueba B: FastAPI + ASGI Entrypoint

### Objetivo
Verificar que la app FastAPI se crea correctamente y el entrypoint ASGI la envuelve.

### Comandos
```bash
# Test importación completa
uv run python -c "
import sys
sys.path.insert(0, 'backend')

# 1. Entrypoint
from workers_entry import Default
print('1. Default:', type(Default))

# 2. App factory
from backend.app.main import create_app
app = create_app()
print('2. App:', app.title, app.version)

# 3. Rutas
routes = [r.path for r in app.routes]
print('3. Rutas totales:', len(routes))
api_routes = [r for r in routes if r.startswith('/api')]
print('   Rutas /api:', len(api_routes))

# 4. Health checks
health_routes = [r for r in routes if 'health' in r]
print('4. Health routes:', health_routes)

# 5. Lifespan
print('5. Lifespan context:', app.router.lifespan_context is not None)
"
```

### Criterios de éxito
- ✅ `Default` es un handler ASGI válido
- ✅ `create_app()` retorna instancia FastAPI
- ✅ Rutas `/health`, `/health/db`, `/api/v1/*` presentes
- ✅ Lifespan configurado

---

## 3. Prueba C: Frontend + Static Assets

### Objetivo
Verificar que el build de frontend genera assets válidos y la configuración SPA está correcta.

### Comandos
```bash
# Build frontend
npm ci && VITE_API_BASE_URL=/api/v1 npm run build

# Verificar salida
ls -la dist/
# Debe contener: index.html, assets/, favicon.svg

# Verificar index.html
head -30 dist/index.html

# Verificar que no hay referencias a localhost en build de producción
grep -r "localhost" dist/ || echo "✅ Sin referencias a localhost"

# Verificar base path
grep 'base' dist/index.html
```

### Criterios de éxito
- ✅ `dist/index.html` existe
- ✅ `dist/assets/` con JS/CSS
- ✅ Sin referencias a `localhost` ni puertos de desarrollo
- ✅ `VITE_API_BASE_URL=/api/v1` usado en build

---

## 4. Prueba D: API Routes + Rutas Relativas

### Objetivo
Verificar que las rutas API están bajo `/api/v1` y el frontend usa rutas relativas.

### Comandos
```bash
# Verificar rutas API en código
uv run python -c "
import sys
sys.path.insert(0, 'backend')
from backend.app.main import create_app
app = create_app()

api_routes = []
for route in app.routes:
    if hasattr(route, 'path') and route.path.startswith('/api'):
        methods = getattr(route, 'methods', set())
        api_routes.append((route.path, methods))

for path, methods in sorted(api_routes):
    print(f'  {methods} {path}')
"

# Verificar frontend API client
grep -r "VITE_API_BASE_URL" src/ || echo "Verificar config"
grep -r "/api/v1" src/services/apiClient.ts | head -5
```

### Criterios de éxito
- ✅ Todas las rutas API bajo `/api/v1/`
- ✅ Frontend usa `/api/v1` relativo (no `localhost:8000`)
- ✅ No hay URLs hardcodeadas de desarrollo

---

## 5. Prueba E: Persistencia D1 (Binding)

### Objetivo
Verificar que el binding D1 está accesible y responde.

**NOTA:** Esta prueba requiere Worker desplegado o `pywrangler dev` autenticado.

### Comandos (desplegado)
```bash
# Health check DB
curl https://nexusecommerceia.ramrmac.workers.dev/health/db

# Consulta directa D1 via wrangler
wrangler d1 execute nexus-db --remote --command="SELECT 1;"
wrangler d1 execute nexus-db --remote --command="SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
```

### Comandos (local con pywrangler dev)
```bash
# Requiere: wrangler login + pywrangler dev
uv run pywrangler dev --config wrangler.toml
# En otra terminal:
curl http://localhost:8787/health/db
```

### Criterios de éxito
- ✅ `/health/db` retorna `{"status":"healthy","database":"connected"}`
- ✅ `wrangler d1 execute` lista tablas creadas
- ✅ Sin errores de binding en logs

---

## 6. Prueba F: Seguridad y Configuración

### Objetivo
Verificar que no hay secretos expuestos y la configuración es segura.

### Comandos
```bash
# Verificar que no hay secretos en código
grep -r "SECRET_KEY" --include="*.py" --include="*.ts" --include="*.js" backend/ src/ | grep -v "get_settings\|os.getenv\|env\." || echo "✅ Sin secretos hardcodeados"

# Verificar que SECRET_KEY usa get_settings
grep -n "SECRET_KEY" backend/app/core/config.py

# Verificar CORS
grep -A5 "CORSMiddleware" backend/app/main.py

# Verificar que PEY_SANDBOX=false solo en producción
grep "PEY_SANDBOX" wrangler.toml .env*

# Verificar que no hay claves JWT por defecto en producción
grep -r "dev-secret-key" --include="*.py" --include="*.toml" . | grep -v ".example" | grep -v "test" || echo "✅ Sin claves por defecto en config real"
```

### Criterios de éxito
- ✅ `SECRET_KEY` leída via `get_settings()` / variable de entorno
- ✅ CORS configurado con origen específico (`https://nexusecommerceia.ramrmac.workers.dev`)
- ✅ `PEY_SANDBOX=false` en producción
- ✅ No hay `dev-secret-key` en configs de producción

---

## 7. Prueba G: Rate Limiting KV

### Objetivo
Verificar que el binding KV funciona para rate limiting.

### Comandos (desplegado)
```bash
# Hacer requests rápidos para probar rate limit
for i in {1..70}; do
  curl -s -o /dev/null -w "%{http_code} " https://nexusecommerceia.ramrmac.workers.dev/health
done
echo ""
# Debe mostrar 200 hasta el límite, luego 429
```

### Criterios de éxito
- ✅ Primeros N requests retornan 200
- ✅ Requests excedidos retornan 429
- ✅ Header `X-RateLimit-Remaining` presente

---

## 8. Prueba H: Workers AI Binding

### Objetivo
Verificar que el binding AI está disponible (para sustituir Ollama local).

### Comandos (desplegado)
```bash
# Test endpoint que use AI (si existe)
curl -X POST https://nexusecommerceia.ramrmac.workers.dev/api/v1/ai/test \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello"}'
# O verificar en logs que binding se inyecta
wrangler tail nexusecommerceia --format=pretty | grep -i ai
```

### Criterios de éxito
- ✅ Binding `AI` inyectado en `workers_entry.py`
- ✅ Disponible en `app.state.ai` via lifespan

---

## 9. Matriz de Estado de Pruebas

| Prueba | Estado | Evidencia | Bloqueante |
|--------|--------|-----------|------------|
| A: SDK workers-py | ⏳ Pendiente | Requiere `uv sync` + `workers-py>=1.95` | **SÍ** (causa raíz del error) |
| B: FastAPI + ASGI | ⏳ Pendiente | Requiere Prueba A | **SÍ** |
| C: Frontend Build | ✅ Verificado | `npm run build` exitoso, `dist/` generado | No |
| D: API Routes | ⏳ Pendiente | Requiere Prueba B | No |
| E: D1 Binding | ⏳ Pendiente | Requiere deploy + D1 real | No (pero crítico para prod) |
| F: Seguridad | ⏳ Pendiente | Revisión de código | No |
| G: Rate Limit KV | ⏳ Pendiente | Requiere deploy + KV real | No |
| H: Workers AI | ⏳ Pendiente | Requiere deploy | No |

---

## 10. Pruebas CRÍTICAS para autorizar deploy

**DEBEN PASAR antes de deploy a producción:**

1. ✅ **Prueba A** — `workers-py >= 1.95` instalado y `workers.asgi` importable
2. ✅ **Prueba B** — FastAPI + ASGI entrypoint funcional
3. ✅ **Prueba C** — Frontend build sin referencias a localhost
4. ⏳ **Prueba E** — D1 binding responde (validar en preview/staging)

**NO deployar si:**
- ❌ Prueba A falla (error original persiste)
- ❌ Prueba B falla (app no inicia)
- ❌ Secrets no configurados en Dashboard

---

## 11. Comandos de Validación Pre-Deploy (Resumen)

```bash
# 1. Instalar toolchain
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env
uv pip install pywrangler

# 2. Build completo
npm ci && VITE_API_BASE_URL=/api/v1 npm run build
uv run pywrangler build --config wrangler.toml

# 3. Validaciones críticas
uv run python -c "
# Test A: SDK
from workers import asgi
print('A: workers.asgi OK')

# Test B: FastAPI
import sys; sys.path.insert(0, 'backend')
from backend.app.main import create_app
app = create_app()
assert '/health' in [r.path for r in app.routes]
assert any(r.path.startswith('/api/v1') for r in app.routes)
print('B: FastAPI routes OK')

# Test C: Entrypoint
from workers_entry import Default
print('C: ASGI entrypoint OK')
"

# 4. Deploy a preview/staging (no producción)
uv run pywrangler deploy --config wrangler.toml --env staging

# 5. Validar en staging
curl https://staging.nexusecommerceia.ramrmac.workers.dev/health
curl https://staging.nexusecommerceia.ramrmac.workers.dev/health/db
curl https://staging.nexusecommerceia.ramrmac.workers.dev/api/v1/health
```

---

## 12. Clasificación de Resultado

| Estado | Significado |
|--------|-------------|
| `ASGI_IMPORT_VALIDATED` | Pruebas A + B pasadas: SDK importable, FastAPI + ASGI funcional |
| `PYTHON_WORKER_DEPLOY_VALIDATED` | Deploy completado + Pruebas C, D, E pasadas en URL real |
| `CODE_CORRECTED_RUNTIME_PENDING` | Código corregido pero runtime no validado (estado actual) |

**Estado actual:** `CODE_CORRECTED_RUNTIME_PENDING`

**Próximo paso:** Ejecutar validaciones locales (Pruebas A, B, C) → Deploy a staging → Validar Pruebas D, E, G → Deploy a producción.