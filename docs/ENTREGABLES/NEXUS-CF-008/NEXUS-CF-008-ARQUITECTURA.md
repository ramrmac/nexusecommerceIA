# NEXUS-CF-008 — Arquitectura Full-Stack Unificada en Cloudflare Workers

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** 2-3 — Arquitectura y Unificación Frontend/Backend

---

## 1. Arquitectura Objetivo

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CLOUDFLARE WORKERS (Single App)                      │
│                    https://nexusecommerceia.ramrmac.workers.dev             │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                    ┌────────────────┴────────────────┐
                    ▼                                 ▼
        ┌─────────────────────────┐         ┌─────────────────────────┐
        │   STATIC ASSETS         │         │   PYTHON WORKER         │
        │   (Frontend React)      │         │   (FastAPI + ASGI)      │
        │                         │         │                         │
        │  / → index.html         │         │  /api/v1/* → FastAPI    │
        │  /login                 │         │                         │
        │  /dashboard             │         │  Workers AI (IA)        │
        │  /products              │         │  KV (Rate Limit)        │
        │  /campaigns             │         │  D1 (Database)          │
        │  /campaigns/*           │         │                         │
        │  /leads                 │         │  Bindings:              │
        │  /workflows             │         │  - ASSETS (frontend)    │
        │  /analytics             │         │  - DB (D1)              │
        │  /settings              │         │  - AI (Workers AI)      │
        │                         │         │  - KV (rate limit)      │
        │  Assets: JS, CSS, IMG   │         │  - R2 (opcional files)  │
        └─────────────────────────┘         └─────────────────────────┘
```

---

## 2. Estructura del Proyecto Unificado

```
nexuscommerceia/
├── wrangler.toml                 # Configuración principal Worker
├── workers_entry.py              # Entrada Python Worker (ASGI)
├── package.json                  # Frontend dependencies
├── pyproject.toml                # Backend dependencies (adaptado)
├── src/                          # Frontend source
│   ├── main.tsx
│   ├── App.tsx
│   ├── pages/
│   ├── components/
│   ├── services/
│   └── ...
├── backend/                      # Backend source (adaptado)
│   ├── app/
│   │   ├── main.py               # FastAPI app factory
│   │   ├── core/
│   │   │   ├── config.py         # Settings (env vars + bindings)
│   │   │   ├── database_d1.py    # D1 driver + SQLAlchemy adapter
│   │   │   ├── crypto.py         # Web Crypto API (JWT + hash)
│   │   │   ├── http_client.py    # fetch/pyfetch wrapper
│   │   │   └── rate_limit_kv.py  # KV-based rate limiting
│   │   ├── models/               # Modelos SQLAlchemy (adaptados D1)
│   │   ├── api/v1/               # Routers + endpoints
│   │   └── services/             # Servicios adaptados
│   └── migrations/               # Scripts D1 (no Alembic)
├── dist/                         # Frontend build output (generado)
├── workers.d.ts                  # TypeScript bindings
└── .env.example                  # Variables de entorno
```

---

## 3. wrangler.toml — Configuración Principal

```toml
name = "nexuscommerceia"
main = "workers_entry.py"
compatibility_date = "2024-12-01"
compatibility_flags = ["python_workers", "global_navigator"]

# Python Worker
[build]
command = "pip install -r requirements.txt && python -m compileall backend"

# Frontend Assets
[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"

# Bindings
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "xxx"

[[kv_namespaces]]
binding = "RATE_LIMIT_KV"
id = "xxx"

[ai]
binding = "AI"

# Secrets (configurar en dashboard)
[vars]
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "false"
PEY_BASE_URL = "https://api.pey.mx"
OLLAMA_DEFAULT_MODEL = "@cf/meta/llama-3-8b-instruct"

# Python dependencies
[python]
version = "3.11"
requirements = "requirements.txt"
```

---

## 4. workers_entry.py — Entrada Python Worker

```python
# workers_entry.py
"""Entrada principal para Cloudflare Python Workers."""

from workers import asgi
from backend.app.main import create_app

# Crear app FastAPI con bindings de Cloudflare
import os
from cloudflare import D1Database, KVNamespace, Ai

# Los bindings se inyectan automáticamente por Workers
DB: D1Database = None  # type: ignore
RATE_LIMIT_KV: KVNamespace = None  # type: ignore
AI: Ai = None  # type: ignore

# Crear app con bindings inyectados
app = create_app(
    d1_database=DB,
    rate_limit_kv=RATE_LIMIT_KV,
    ai_binding=AI,
)

# Adaptador ASGI oficial de Cloudflare
Default = asgi.entrypoint(app)
```

---

## 5. Backend Adaptado — Core Modules

### 5.1 Configuración (backend/app/core/config.py)

```python
# backend/app/core/config.py
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # App
    APP_NAME: str = "Nexus Affiliate Commerce AI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = Field(..., min_length=32)  # Requerido en prod
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    CORS_ORIGINS: List[str] = ["https://nexusecommerceia.ramrmac.workers.dev"]
    
    # Pey/CoDi
    PEY_API_KEY: Optional[str] = None
    PEY_API_SECRET: Optional[str] = None
    PEY_MERCHANT_ID: Optional[str] = None
    PEY_SANDBOX: bool = False
    PEY_BASE_URL: str = "https://api.pey.mx"
    PEY_WEBHOOK_SECRET: Optional[str] = None
    PEY_WEBHOOK_PUBLIC_URL: str = ""
    
    # AI
    OLLAMA_DEFAULT_MODEL: str = "@cf/meta/llama-3-8b-instruct"
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore",
    }

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

### 5.2 Base de Datos D1 + SQLAlchemy Adapter (backend/app/core/database_d1.py)

```python
# backend/app/core/database_d1.py
"""Driver D1 personalizado para SQLAlchemy."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text, Column, String, MetaData
from cloudflare import D1Database

class D1Dialect:
    """Dialecto D1 mínimo para SQLAlchemy."""
    name = "d1"
    driver = "d1"
    
    def __init__(self, db: D1Database):
        self.db = db
    
    async def execute(self, query: str, params: Tuple = ()) -> Any:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        return await stmt.run()
    
    async def fetchall(self, query: str, params: Tuple = ()) -> List[dict]:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        result = await stmt.all()
        return [dict(row) for row in result.results] if result.results else []
    
    async def fetchone(self, query: str, params: Tuple = ()) -> Optional[dict]:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        result = await stmt.first()
        return dict(result) if result else None

class D1AsyncEngine:
    """Wrapper async engine compatible con SQLAlchemy."""
    
    def __init__(self, db: D1Database):
        self.dialect = D1Dialect(db)
        self.db = db
    
    async def connect(self):
        return D1Connection(self.dialect)
    
    def begin(self):
        return D1Transaction(self.dialect)

class D1Connection:
    def __init__(self, dialect: D1Dialect):
        self.dialect = dialect
    
    async def execute(self, clause, *args, **kwargs):
        # Convertir cláusula SQLAlchemy a SQL string
        from sqlalchemy.sql.compiler import SQLCompiler
        from sqlalchemy.dialects.sqlite import SQLiteDialect
        
        compiler = SQLCompiler(SQLiteDialect(), clause)
        sql, params = compiler.process(clause), []
        return await self.dialect.execute(sql, tuple(params))
    
    async def commit(self): pass
    async def rollback(self): pass
    async def close(self): pass

class D1Transaction:
    def __init__(self, dialect: D1Dialect):
        self.dialect = dialect
        self.conn = D1Connection(dialect)
    
    async def __aenter__(self): return self.conn
    async def __aexit__(self, *args): pass

# Session factory
class D1SessionFactory:
    def __init__(self, db: D1Database):
        self.engine = D1AsyncEngine(db)
    
    async def __call__(self) -> AsyncSession:
        from sqlalchemy.ext.asyncio import AsyncSession
        return AsyncSession(bind=self.engine, expire_on_commit=False)

# Dependency para FastAPI
async def get_db_d1() -> AsyncGenerator[AsyncSession, None]:
    # Se inicializa en lifespan con el binding real
    async with D1SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Variables globales (se inyectan en lifespan)
D1SessionLocal = None
D1Engine = None

async def init_db_d1(db: D1Database):
    """Inicializar tablas en D1."""
    global D1SessionLocal, D1Engine
    D1Engine = D1AsyncEngine(db)
    D1SessionLocal = D1SessionFactory(db)
    
    # Crear tablas via SQL directo (D1 no soporta SQLAlchemy create_all nativo)
    await _create_tables_d1(db)

async def close_db_d1():
    pass  # D1 no requiere close explícito
```

### 5.3 Criptografía Web Crypto (backend/app/core/crypto.py)

```python
# backend/app/core/crypto.py
"""Criptografía compatible con Cloudflare Workers (Web Crypto API)."""

import base64
import hashlib
import hmac
import json
import time
from typing import Optional, Dict, Any
from passlib.context import CryptContext

# Para Workers: usar Web Crypto API via pyodide
try:
    from js import crypto, TextEncoder, Uint8Array
    HAS_WEB_CRYPTO = True
except ImportError:
    HAS_WEB_CRYPTO = False
    # Fallback para desarrollo local
    import secrets

class WebCryptoJWT:
    """JWT HS256 usando Web Crypto API."""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    async def _get_key(self):
        if HAS_WEB_CRYPTO:
            encoder = TextEncoder.new()
            key_data = encoder.encode(self.secret_key)
            return await crypto.subtle.importKey(
                "raw", key_data, 
                {"name": "HMAC", "hash": "SHA-256"}, 
                False, ["sign", "verify"]
            )
        else:
            # Fallback local: usar HMAC estándar
            return self.secret_key
    
    async def create_token(self, payload: Dict[str, Any], expires_delta: int = 1800) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        now = int(time.time())
        payload = {**payload, "iat": now, "exp": now + expires_delta}
        
        header_b64 = base64.urlsafe_b64encode(json.dumps(header, separators=(",", ":")).encode()).decode().rstrip("=")
        payload_b64 = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
        signing_input = f"{header_b64}.{payload_b64}"
        
        if HAS_WEB_CRYPTO:
            key = await self._get_key()
            encoder = TextEncoder.new()
            sig_bytes = await crypto.subtle.sign("HMAC", key, encoder.encode(signing_input))
            signature = base64.urlsafe_b64encode(Uint8Array.new(sig_bytes)).decode().rstrip("=")
        else:
            # Fallback local
            signature = base64.urlsafe_b64encode(
                hmac.new(self.secret_key.encode(), signing_input.encode(), hashlib.sha256).digest()
            ).decode().rstrip("=")
        
        return f"{signing_input}.{signature}"
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            header_b64, payload_b64, signature_b64 = token.split(".")
            signing_input = f"{header_b64}.{payload_b64}"
            
            # Verificar firma
            if HAS_WEB_CRYPTO:
                key = await self._get_key()
                encoder = TextEncoder.new()
                sig_bytes = base64.urlsafe_b64decode(signature_b64 + "==")
                valid = await crypto.subtle.verify(
                    "HMAC", key, Uint8Array.new(sig_bytes), encoder.encode(signing_input)
                )
                if not valid:
                    return None
            else:
                # Fallback local
                expected_sig = base64.urlsafe_b64encode(
                    hmac.new(self.secret_key.encode(), signing_input.encode(), hashlib.sha256).digest()
                ).decode().rstrip("=")
                if not hmac.compare_digest(signature_b64, expected_sig):
                    return None
            
            # Decodificar payload
            payload = json.loads(base64.urlsafe_b64decode(payload_b64 + "==").decode())
            
            # Verificar expiración
            if payload.get("exp", 0) < int(time.time()):
                return None
            
            return payload
        except Exception:
            return None

class WebCryptoHash:
    """Hash de contraseñas compatible con Workers (scrypt via Web Crypto)."""
    
    async def hash_password(self, password: str) -> str:
        if HAS_WEB_CRYPTO:
            # Usar PBKDF2 via Web Crypto
            encoder = TextEncoder.new()
            salt = crypto.getRandomValues(Uint8Array.new(16))
            password_key = await crypto.subtle.importKey(
                "raw", encoder.encode(password), "PBKDF2", False, ["deriveBits"]
            )
            derived = await crypto.subtle.deriveBits(
                {"name": "PBKDF2", "hash": "SHA-256", "salt": salt, "iterations": 100000},
                password_key, 256
            )
            hash_bytes = Uint8Array.new(derived)
            return f"pbkdf2_sha256$100000${base64.b64encode(salt).decode()}${base64.b64encode(hash_bytes).decode()}"
        else:
            # Fallback: bcrypt via passlib (solo local)
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            return pwd_context.hash(password)
    
    async def verify_password(self, plain: str, hashed: str) -> bool:
        if hashed.startswith("pbkdf2_sha256$"):
            _, iterations, salt_b64, hash_b64 = hashed.split("$")
            iterations = int(iterations)
            salt = base64.b64decode(salt_b64)
            expected_hash = base64.b64decode(hash_b64)
            
            if HAS_WEB_CRYPTO:
                encoder = TextEncoder.new()
                password_key = await crypto.subtle.importKey(
                    "raw", encoder.encode(plain), "PBKDF2", False, ["deriveBits"]
                )
                derived = await crypto.subtle.deriveBits(
                    {"name": "PBKDF2", "hash": "SHA-256", "salt": salt, "iterations": iterations},
                    password_key, 256
                )
                return hmac.compare_digest(Uint8Array.new(derived), expected_hash)
            else:
                # Fallback local
                from passlib.context import CryptContext
                pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                return pwd_context.verify(plain, hashed)
        else:
            # Fallback bcrypt
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            return pwd_context.verify(plain, hashed)

# Instancias globales
jwt_handler = None
hash_handler = None

def init_crypto(secret_key: str):
    global jwt_handler, hash_handler
    jwt_handler = WebCryptoJWT(secret_key)
    hash_handler = WebCryptoHash()
```

### 5.4 HTTP Client (backend/app/core/http_client.py)

```python
# backend/app/core/http_client.py
"""HTTP Client compatible con Workers (fetch/pyfetch)."""

import json
from typing import Any, Dict, Optional
from urllib.parse import urlencode

try:
    from pyfetch import pyfetch
    HAS_PYFETCH = True
except ImportError:
    HAS_PYFETCH = False

class FetchClient:
    """Wrapper sobre pyfetch/fetch para Workers."""
    
    async def request(
        self,
        method: str,
        url: str,
        *,
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict] = None,
        data: Optional[str] = None,
        params: Optional[Dict] = None,
        timeout: float = 30.0
    ) -> Dict[str, Any]:
        
        # Construir URL con query params
        if params:
            url = f"{url}?{urlencode(params)}"
        
        # Preparar headers
        request_headers = {"Content-Type": "application/json"}
        if headers:
            request_headers.update(headers)
        
        # Preparar body
        body = None
        if json_data is not None:
            body = json.dumps(json_data)
        elif data is not None:
            body = data
        
        if HAS_PYFETCH:
            response = await pyfetch(
                url,
                method=method,
                headers=request_headers,
                body=body,
            )
            return {
                "status": response.status,
                "data": await response.json() if response.headers.get("content-type", "").startswith("application/json") else await response.text(),
                "headers": dict(response.headers),
            }
        else:
            # Fallback para desarrollo local
            import httpx
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.request(method, url, headers=request_headers, json=json_data, data=data, params=params)
                return {
                    "status": response.status_code,
                    "data": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                    "headers": dict(response.headers),
                }
    
    async def get(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("GET", url, **kwargs)
    
    async def post(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("POST", url, **kwargs)
    
    async def put(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("PUT", url, **kwargs)
    
    async def patch(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("PATCH", url, **kwargs)
    
    async def delete(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("DELETE", url, **kwargs)

# Instancia global
fetch_client = FetchClient()
```

### 5.5 Rate Limiting KV (backend/app/core/rate_limit_kv.py)

```python
# backend/app/core/rate_limit_kv.py
"""Rate limiting basado en Cloudflare KV."""

import time
from typing import Optional
from cloudflare import KVNamespace

class KVRateLimiter:
    def __init__(self, kv: KVNamespace):
        self.kv = kv
    
    async def check_limit(self, key: str, limit: int, window: int) -> bool:
        """Verificar y consumir rate limit. Retorna True si permitido."""
        now = time.time()
        storage_key = f"ratelimit:{key}"
        
        current = await self.kv.get(storage_key, type="json") or {"count": 0, "reset": now + window}
        
        if now > current["reset"]:
            current = {"count": 0, "reset": now + window}
        
        if current["count"] >= limit:
            return False
        
        current["count"] += 1
        await self.kv.put(storage_key, current, expiration_ttl=window)
        return True
    
    async def get_remaining(self, key: str, limit: int, window: int) -> int:
        current = await self.kv.get(f"ratelimit:{key}", type="json")
        if not current:
            return limit
        if time.time() > current["reset"]:
            return limit
        return max(0, limit - current["count"])

# Dependency para FastAPI
async def rate_limit_dependency(
    request: Request,
    limit: int = 60,
    window: int = 60,
    key_func = None
):
    if key_func is None:
        key_func = lambda r: r.client.host if r.client else "anonymous"
    
    limiter: KVRateLimiter = request.app.state.rate_limiter
    key = key_func(request)
    
    allowed = await limiter.check_limit(key, limit, window)
    if not allowed:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again in {window} seconds."
        )
    
    remaining = await limiter.get_remaining(key, limit, window)
    request.headers["X-RateLimit-Remaining"] = str(remaining)
```

---

## 6. Main App Adaptado (backend/app/main.py)

```python
# backend/app/main.py
"""FastAPI App adaptada para Cloudflare Workers."""

from contextlib import asynccontextmanager
from typing import Dict, Any, Optional
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from app.core.config import get_settings
from app.core.database_d1 import init_db_d1, close_db_d1, get_db_d1
from app.core.crypto import init_crypto, jwt_handler, hash_handler
from app.core.rate_limit_kv import KVRateLimiter
from app.api.v1.router import api_router

settings = get_settings()

# Variables globales para bindings (se inyectan en lifespan)
d1_database = None
rate_limit_kv = None
ai_binding = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global d1_database, rate_limit_kv, ai_binding
    
    # Inicializar crypto
    init_crypto(settings.SECRET_KEY)
    
    # Inicializar DB D1
    await init_db_d1(d1_database)
    
    # Rate limiter
    app.state.rate_limiter = KVRateLimiter(rate_limit_kv)
    
    # AI binding
    app.state.ai = ai_binding
    
    yield
    
    await close_db_d1()

def create_app(
    d1_database: Optional[Any] = None,
    rate_limit_kv: Optional[Any] = None,
    ai_binding: Optional[Any] = None
) -> FastAPI:
    global d1_database, rate_limit_kv, ai_binding
    
    # Guardar bindings para lifespan
    d1_database = d1_database
    rate_limit_kv = rate_limit_kv
    ai_binding = ai_binding
    
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Backend API for Nexus Affiliate Commerce AI",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Middleware request ID
    @app.middleware("http")
    async def correlation_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or "worker-request"
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
    
    # Health checks
    @app.get("/health", tags=["Health"])
    async def health_check() -> Dict[str, Any]:
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }
    
    @app.get("/health/db", tags=["Health"])
    async def health_check_db() -> Dict[str, Any]:
        try:
            async with d1_database.prepare("SELECT 1").bind().run() as result:
                pass
            return {"status": "healthy", "database": "connected"}
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={"status": "unhealthy", "database": "disconnected", "error": str(e)},
            )
    
    # Include API router
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    
    return app

# Para Workers
def get_app(
    d1_database: Optional[Any] = None,
    rate_limit_kv: Optional[Any] = None,
    ai_binding: Optional[Any] = None
) -> FastAPI:
    return create_app(d1_database, rate_limit_kv, ai_binding)

app = create_app()
```

---

## 7. Frontend Integration

### 7.1 Vite Config para Workers

```typescript
// vite.config.ts
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    outDir: 'dist',
    sourcemap: false,
    minify: 'esbuild',
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          charts: ['recharts'],
        },
      },
    },
  },
  // Base path para Workers Static Assets
  base: '/',
})
```

### 7.2 API Client (ya compatible)

```typescript
// src/services/apiClient.ts - YA COMPATIBLE
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
// Usa URLs relativas /api/v1/* que Workers enruta al backend Python
```

---

## 8. Migración de Datos — SQLite → D1

### 8.1 Script de Migración

```python
# scripts/migrate_to_d1.py
"""Migrar datos de SQLite local a Cloudflare D1."""

import asyncio
import sqlite3
from cloudflare import D1Database

async def migrate_sqlite_to_d1(sqlite_path: str, d1: D1Database):
    # Conectar SQLite origen
    conn = sqlite3.connect(sqlite_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obtener tablas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall() if not row[0].startswith('_')]
    
    for table in tables:
        print(f"Migrando {table}...")
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        
        if not rows:
            continue
        
        # Obtener columnas
        columns = [desc[0] for desc in cursor.description]
        placeholders = ", ".join(["?" for _ in columns])
        columns_str = ", ".join(columns)
        
        # Insertar en D1 por lotes
        for row in rows:
            values = tuple(row)
            await d1.prepare(
                f"INSERT OR REPLACE INTO {table} ({columns_str}) VALUES ({placeholders})"
            ).bind(*values).run()
        
        print(f"  ✅ {len(rows)} filas migradas")
    
    conn.close()
    print("Migración completada")

# Ejecutar: python scripts/migrate_to_d1.py
```

---

## 9. Despliegue — Workers Builds

### 9.1 GitHub Actions Workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy to Cloudflare Workers

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node
        uses: actions/setup-node@v4
        with:
          node-version: '20'
      
      - name: Build Frontend
        run: |
          npm ci
          VITE_API_BASE_URL=/api/v1 npm run build
      
      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install Python deps
        run: |
          pip install -r requirements.txt
      
      - name: Deploy to Cloudflare Workers
        uses: cloudflare/wrangler-action@v3
        with:
          apiToken: ${{ secrets.CF_API_TOKEN }}
          accountId: ${{ secrets.CF_ACCOUNT_ID }}
        env:
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          PEY_API_KEY: ${{ secrets.PEY_API_KEY }}
          PEY_API_SECRET: ${{ secrets.PEY_API_SECRET }}
          PEY_WEBHOOK_SECRET: ${{ secrets.PEY_WEBHOOK_SECRET }}
```

---

## 10. Costos y Límites — Plan Gratuito Cloudflare

| Recurso | Límite Gratuito | Suficiente para Nexus |
|---------|-----------------|----------------------|
| Workers Requests | 100,000/día | ✅ (~3M/mes) |
| Workers CPU | 10ms/request | ✅ |
| Workers Memory | 128MB | ✅ |
| Python Workers | 100,000 invocaciones/día | ✅ |
| Static Assets | 500,000 requests/mes | ✅ |
| D1 Database | 5GB storage, 5M row reads/día | ✅ |
| D1 Queries | 100,000/día | ⚠️ Monitorear |
| KV | 1GB, 1M reads/día | ✅ Rate limiting |
| Workers AI | 10,000 neurones/día | ⚠️ Modelo pequeño |
| R2 | 10GB | ✅ Opcional |

**Conclusión:** El plan gratuito cubre las necesidades de demo/hackatón.

---

## 10. Resumen de Cambios Requeridos

| Archivo | Cambio | Prioridad |
|---------|--------|-----------|
| `wrangler.toml` | Nuevo (config principal) | Crítico |
| `workers_entry.py` | Nuevo (entrada ASGI) | Crítico |
| `backend/app/main.py` | Adaptar lifespan + bindings | Crítico |
| `backend/app/core/config.py` | Quitar defaults inseguros | Crítico |
| `backend/app/core/database_d1.py` | Nuevo (driver D1) | Crítico |
| `backend/app/core/crypto.py` | Nuevo (Web Crypto JWT + hash) | Crítico |
| `backend/app/core/http_client.py` | Nuevo (fetch wrapper) | Alto |
| `backend/app/core/rate_limit_kv.py` | Nuevo (KV rate limit) | Alto |
| `backend/app/core/database.py` | Deprecated → database_d1.py | Alto |
| `backend/app/models/*.py` | Adaptar dialectos PG_UUID → D1 compatible | Alto |
| `backend/app/services/ollama.py` | Reemplazar → Workers AI | Medio |
| `backend/app/services/auth.py` | Usar crypto.py | Alto |
| `requirements.txt` | Generar desde pyproject.toml (sin uvicorn, aiosqlite, etc.) | Crítico |
| `vite.config.ts` | base: '/' | Bajo |
| `.github/workflows/deploy.yml` | Nuevo (CI/CD) | Alto |

---

## 11. Clasificación

**ARQUITECTURA_DEFINIDA**

> Arquitectura completa definida para unificación en Cloudflare Workers. 
> Requiere implementación de 3 componentes críticos (D1 driver, Web Crypto, fetch wrapper) 
> y adaptación de modelos/servicios. Estimación: 15-20 días de desarrollo.