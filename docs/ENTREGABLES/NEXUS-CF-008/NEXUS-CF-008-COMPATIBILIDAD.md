# NEXUS-CF-008 — Fase 1: Matriz de Compatibilidad Python Workers

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Objetivo:** Evaluar compatibilidad real de cada dependencia con Cloudflare Python Workers (Pyodide)

---

## 1. Contexto Técnico: Cloudflare Python Workers

### 1.1 Runtime
- **Motor:** Pyodide (CPython compilado a WebAssembly)
- **Versión Python:** 3.11+ (Pyodide 0.26+)
- **Entorno:** Single-threaded, no multiprocessing, no threading real
- **Sistema de archivos:** Virtual (MEMFS/IDBFS), no acceso directo a disco
- **Red:** Fetch API nativo (no sockets TCP raw)
- **Límites:** 128MB memoria, 30s CPU por request (plan gratuito)

### 1.2 Adaptador ASGI Oficial
```python
# workers_entry.py
from workers import asgi
from app.main import app

Default = asgi.entrypoint(app)
```

### 1.3 Static Assets Binding
```toml
# wrangler.toml
[assets]
directory = "dist"
binding = "ASSETS"
```

---

## 2. Matriz de Compatibilidad — Dependencias Backend

| Dependencia | Versión | Compatible | Adaptación Requerida | Alternativa / Notas |
|-------------|---------|------------|----------------------|---------------------|
| **fastapi** | 0.168.x | ✅ Parcial | Requiere Starlette compatible | Funciona con adaptador ASGI |
| **starlette** | 0.38.x (transitivo) | ✅ Parcial | Routing, middleware OK | Base de FastAPI |
| **uvicorn** | 0.57.x | ❌ **NO** | Server HTTP nativo no necesario | Workers maneja HTTP |
| **sqlalchemy** | 2.1.x | ⚠️ Parcial | Dialectos nativos no funcionan | Requiere driver D1 personalizado |
| **alembic** | 1.20.x | ❌ **NO** | File I/O, subprocess | Migraciones via script deploy |
| **pydantic** | 2.14.x | ✅ Sí | Core compatible | Validación OK |
| **pydantic-settings** | 2.16.x | ✅ Sí | Lee env vars | Funciona |
| **httpx** | 0.29.x | ⚠️ Parcial | HTTP/2, sockets no disponibles | Usar `fetch` nativo / `pyfetch` |
| **python-jose** | 3.5.x | ❌ **NO** | Criptografía C (cryptography) | Workers-compatible JWT |
| **passlib** | 1.9.x | ❌ **NO** | bcrypt C extension | Workers-compatible hash |
| **bcrypt** | 5.1.x | ❌ **NO** | Extensión C nativa | Web Crypto API / scrypt-js |
| **python-multipart** | 0.0.34 | ⚠️ Parcial | Parsing form data | FormData nativo Workers |
| **aiosqlite** | 0.22.x | ❌ **NO** | Driver nativo + file I/O | **Migración obligatoria a D1** |
| **asyncpg** | 0.29.x | ❌ **NO** | Driver PostgreSQL nativo | **Migración obligatoria a D1** |
| **greenlet** | 3.5.x | ❌ **NO** | Extensión C para async | No necesario en Pyodide |
| **email-validator** | 2.4.x | ✅ Sí | Python puro | Funciona |
| **asyncpg** | 0.29.x | ❌ **NO** | Driver nativo PostgreSQL | D1 binding |
| **slowapi** | 0.1.9 | ❌ **NO** | Memoria local, threading | KV-based rate limiting |
| **httpx** (ollama) | 0.29.x | ❌ **NO** | HTTP client nativo | `pyfetch` / Fetch API |

---

## 3. Análisis Detallado — Bloqueadores Críticos

### 3.1 Base de Datos — **BLOQUEADOR MAYOR**

| Componente | Problema | Solución |
|------------|----------|----------|
| `sqlite+aiosqlite` | File I/O + driver nativo | **Cloudflare D1** (SQLite compatible) |
| `asyncpg` (PostgreSQL) | Driver nativo + TCP sockets | **D1** o **Hyperdrive** |
| `SQLAlchemy` dialects | Dialectos compilados | Driver D1 personalizado |
| `Alembic` migraciones | File I/O + subprocess | Scripts deploy + D1 CLI |
| Transacciones async | greenlet requerido | Pyodide async nativo |

**Arquitectura D1 Requerida:**
```python
# app/core/database_d1.py
from cloudflare import D1Database

class D1Session:
    def __init__(self, db: D1Database):
        self.db = db
    
    async def execute(self, query: str, params: tuple = ()):
        result = await self.db.prepare(query).bind(*params).run()
        return result
    
    async def fetchall(self, query: str, params: tuple = ()):
        result = await self.db.prepare(query).bind(*params).all()
        return result
```

### 3.2 Criptografía — **BLOQUEADOR MAYOR**

| Librería | Uso Actual | Alternativa Workers |
|----------|------------|---------------------|
| `bcrypt` | Hash passwords | **Web Crypto API** (SubtleCrypto) |
| `passlib` | Abstracción hash | Implementar scrypt/PBKDF2 nativo |
| `python-jose` | JWT HS256 | **Web Crypto API** (sign/verify) |
| `cryptography` (transitivo) | TLS, certificados | No necesario (Workers maneja TLS) |

**Implementación JWT nativa:**
```javascript
// Workers Crypto API para JWT
async function createJWT(payload, secret) {
  const encoder = new TextEncoder();
  const key = await crypto.subtle.importKey(
    'raw', encoder.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']
  );
  const header = btoa(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const body = btoa(JSON.stringify(payload));
  const signature = await crypto.subtle.sign('HMAC', key, encoder.encode(`${header}.${body}`));
  return `${header}.${body}.${btoa(String.fromCharCode(...new Uint8Array(signature)))}`;
}
```

### 3.3 HTTP Client — **BLOQUEADOR MEDIO**

| Uso Actual | Problema | Solución |
|------------|----------|----------|
| `httpx.AsyncClient` → Ollama | Sockets TCP, HTTP/2 | `pyfetch` / `fetch` API |
| `httpx` → PEY webhooks | HTTP externo | `fetch` nativo |
| `httpx` → APIs afiliados | HTTP externo | `fetch` nativo |

**Migración a Fetch:**
```python
# app/core/http_client.py
async def fetch_json(url: str, method: str = "GET", **kwargs):
    import pyfetch
    response = await pyfetch(url, method=method, **kwargs)
    return await response.json()
```

### 3.4 Rate Limiting — **BLOQUEADOR MEDIO**

| Componente | Problema | Solución |
|------------|----------|----------|
| `slowapi` + `limits` | Memoria local, threading | **Cloudflare KV** + sliding window |
| `limiter.limit("5/minute")` | Decorador no portable | Middleware personalizado |

**Implementación KV Rate Limit:**
```python
# app/core/rate_limit_kv.py
from cloudflare import KVNamespace

class KVRateLimiter:
    def __init__(self, kv: KVNamespace):
        self.kv = kv
    
    async def check_limit(self, key: str, limit: int, window: int) -> bool:
        current = await self.kv.get(f"ratelimit:{key}", type="json") or {"count": 0, "reset": 0}
        now = time.time()
        if now > current["reset"]:
            current = {"count": 0, "reset": now + window}
        if current["count"] >= limit:
            return False
        current["count"] += 1
        await self.kv.put(f"ratelimit:{key}", current)
        return True
```

---

## 4. Servicios Externos — Compatibilidad

| Servicio | Integración Actual | Compatible Workers | Adaptación |
|----------|-------------------|-------------------|------------|
| **Ollama (localhost)** | `httpx` → `http://localhost:11434` | ❌ **NO** | **Workers AI** (Llama, etc.) o API externa (HF, OpenRouter) |
| **PEY/CoDi** | `httpx` → API REST + webhooks | ✅ Parcial | `fetch` nativo, webhooks → Worker endpoint |
| **AWIN/Amazon** | `httpx` → APIs afiliados | ✅ Parcial | `fetch` nativo |
| **WhatsApp** | Webhook + API | ✅ Parcial | `fetch` nativo |
| **PEY Webhooks** | Endpoint `/webhooks/pey` | ✅ Sí | Worker endpoint público |

### 4.1 Ollama → Workers AI
```python
# app/services/ai_provider.py
class AIProvider:
    async def generate(self, prompt: str, model: str = "@cf/meta/llama-3-8b-instruct"):
        # Usar Workers AI binding
        response = await env.AI.run(model, {"prompt": prompt})
        return response.response
```

---

## 5. Frontend — Compatibilidad (Ya Compatible)

| Aspecto | Estado | Notas |
|---------|--------|-------|
| React 19 + Vite 8 | ✅ Compatible | Build estático → Static Assets |
| React Router 7 | ✅ Compatible | SPA fallback en Worker |
| Axios | ✅ Compatible | Funciona en browser |
| Recharts | ✅ Compatible | Solo client-side |
| Tailwind 4 | ✅ Compatible | Build-time only |
| TypeScript 7 | ✅ Compatible | Build-time only |

**Cambio requerido:** `VITE_API_BASE_URL=/api/v1` (ya implementado en CF-006)

---

## 6. Resumen de Esfuerzo de Migración

| Componente | Esfuerzo | Riesgo | Prioridad |
|------------|----------|--------|-----------|
| **DB: SQLite → D1 + Driver personalizado** | **Alto** | **Crítico** | 1 |
| **Auth: bcrypt/jose → Web Crypto** | **Alto** | **Crítico** | 1 |
| **HTTP: httpx → fetch/pyfetch** | Medio | Medio | 2 |
| **Rate Limit: slowapi → KV** | Medio | Medio | 2 |
| **Olloma → Workers AI** | Medio | Medio | 3 |
| **Alembic → Scripts D1** | Bajo | Bajo | 4 |
| **uvicorn → Workers ASGI** | Bajo | Bajo | 1 (config) |
| **Frontend build** | Bajo | Bajo | 1 (config) |

---

## 6. Estimación de Tiempo

| Fase | Actividad | Tiempo Estimado |
|------|-----------|-----------------|
| **Fase 1** | Prototipo: FastAPI + ASGI + D1 en Worker | 2-3 días |
| **Fase 2** | Auth compatible (JWT + hash) | 1-2 días |
| **Fase 3** | Migración modelos + repositorios a D1 | 3-5 días |
| **Fase 4** | Servicios (Ollama→Workers AI, HTTP→fetch) | 2-3 días |
| **Fase 4** | Rate limiting KV | 1 día |
| **Fase 5** | Unificación Worker + Static Assets | 1-2 días |
| **Fase 6** | Testing regresión + deploy | 2-3 días |
| **TOTAL** | | **12-19 días** |

---

## 7. Decisiones Pendientes

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Base de datos** | D1 / D1 + Hyperdrive / Neon (PostgreSQL) | **D1** (nativo Workers, free tier) |
| **Auth crypto** | Web Crypto API / @noble/hashes / scrypt-js | **Web Crypto API** (nativo, sin deps) |
| **IA Provider** | Workers AI / Hugging Face / OpenRouter / Desactivar | **Workers AI** (gratis, nativo) |
| **Rate limiting** | KV / Durable Objects / Cloudflare Turnstile | **KV** (simple, incluido) |
| **Migraciones** | Scripts deploy / D1 CLI / Wrangler D1 | **Wrangler D1 + scripts** |

---

## 8. Clasificación Fase 1

**COMPATIBILIDAD_VALIDADA_CON_BLOQUEADORES**

> La migración es **técnicamente viable** pero requiere **cambios significativos** en 3 áreas críticas:
> 1. **Base de datos** (SQLite → D1 + driver SQLAlchemy personalizado)
> 2. **Criptografía** (bcrypt/jose → Web Crypto API nativo)
> 3. **HTTP Client** (httpx → fetch/pyfetch)
> 
> **No hay bloqueadores insalvables**, pero el esfuerzo es considerable (~15 días). Se recomienda prototipo aislado (Etapa B) antes de comprometer migración completa.