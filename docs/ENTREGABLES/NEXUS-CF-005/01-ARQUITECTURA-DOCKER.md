# NEXUS-CF-005 — Fase 1: Arquitectura Docker

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Visión General de la Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        INTERNET PÚBLICO (HTTPS)                             │
│                    https://nexusecommerceia.ramrmac.workers.dev             │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    CLOUDFLARE PAGES / WORKERS                               │
│  Frontend Estático (React Build)                                            │
│  - Sirve /, /login, /dashboard, /products, etc.                            │
│  - Proxy /api/* → Backend Remoto                                            │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                    ┌────────────────┴────────────────┐
                    ▼                                 ▼
        ┌─────────────────────┐            ┌─────────────────────┐
        │   FRONTEND (Nginx)  │            │   BACKEND (FastAPI) │
        │   Puerto 80/443     │◄──────────►│   Puerto 8000       │
        │   Archivos estáticos│  /api/v1/* │   API REST + JWT    │
        └─────────────────────┘            └──────────┬──────────┘
                                                      │
                        ┌─────────────────────────────┼─────────────────────────────┐
                        ▼                             ▼                             ▼
              ┌─────────────────┐           ┌─────────────────┐           ┌─────────────────┐
              │  POSTGRESQL     │           │     OLLAMA      │           │   REDIS (opc)   │
              │  (Neon/Supabase │           │  (Sidecar opt)  │           │   Cache/Rate    │
              │   o Volume)     │           │  qwen2:1.5b     │           │   Limit         │
              │  Puerto 5432    │           │  Puerto 11434   │           │  Puerto 6379    │
              └─────────────────┘           └─────────────────┘           └─────────────────┘
```

---

## 2. Servicios Docker Compose

### 2.1 `docker-compose.yml` (Desarrollo Local)

```yaml
version: '3.8'

services:
  # ─────────────────────────────────────────────────────────────
  # FRONTEND - Nginx sirviendo build estático
  # ─────────────────────────────────────────────────────────────
  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
      target: production
    container_name: nexus-frontend
    ports:
      - "8080:80"
    environment:
      - VITE_API_BASE_URL=/api/v1
    depends_on:
      - backend
    networks:
      - nexus-network
    healthcheck:
      test: ["CMD", "wget", "-q", "--spider", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # ─────────────────────────────────────────────────────────────
  # BACKEND - FastAPI + Uvicorn
  # ─────────────────────────────────────────────────────────────
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
      target: production
    container_name: nexus-backend
    expose:
      - "8000"
    environment:
      - ENVIRONMENT=development
      - DEBUG=true
      - DATABASE_URL=postgresql+asyncpg://nexus:nexus@db:5432/nexus
      - CORS_ORIGINS=["http://localhost:8080","http://127.0.0.1:8080"]
      - SECRET_KEY=${SECRET_KEY:-dev-secret-key-change-in-production}
      - ALGORITHM=HS256
      - ACCESS_TOKEN_EXPIRE_MINUTES=30
      - OLLAMA_BASE_URL=http://ollama:11434
      - OLLAMA_DEFAULT_MODEL=qwen2:1.5b
      - PEY_SANDBOX=true
      - PEY_BASE_URL=https://api.sandbox.pey.mx
      - PEY_API_KEY=${PEY_API_KEY}
      - PEY_WEBHOOK_SECRET=${PEY_WEBHOOK_SECRET}
      - PEY_WEBHOOK_PUBLIC_URL=http://localhost:8080/api/v1/payments/webhooks/pey
    volumes:
      - ./backend:/app/backend:ro  # Solo para desarrollo con reload
    depends_on:
      db:
        condition: service_healthy
      ollama:
        condition: service_started
    networks:
      - nexus-network
    healthcheck:
      test: ["CMD", "wget", "-q", "--spider", "http://localhost:8000/health/ready"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 20s

  # ─────────────────────────────────────────────────────────────
  # DATABASE - PostgreSQL (Producción) / SQLite (Desarrollo opcional)
  # ─────────────────────────────────────────────────────────────
  db:
    image: postgres:16-alpine
    container_name: nexus-db
    environment:
      - POSTGRES_DB=nexus
      - POSTGRES_USER=nexus
      - POSTGRES_PASSWORD=${DB_PASSWORD:-nexus}
    volumes:
      - nexus-db-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - nexus-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U nexus -d nexus"]
      interval: 10s
      timeout: 5s
      retries: 5

  # ─────────────────────────────────────────────────────────────
  # OLLAMA - Servicio de IA (OPCIONAL - Desactivable)
  # ─────────────────────────────────────────────────────────────
  ollama:
    image: ollama/ollama:latest
    container_name: nexus-ollama
    environment:
      - OLLAMA_MODELS=/root/.ollama/models
      - OLLAMA_KEEP_ALIVE=5m
    volumes:
      - ollama-data:/root/.ollama
    ports:
      - "11434:11434"
    networks:
      - nexus-network
    deploy:
      resources:
        limits:
          memory: 3G
        reservations:
          memory: 2G
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s
    profiles:
      - ai  # Solo se levanta con: docker-compose --profile ai up

  # ─────────────────────────────────────────────────────────────
  # REDIS - Cache y Rate Limiting (OPCIONAL)
  # ─────────────────────────────────────────────────────────────
  redis:
    image: redis:7-alpine
    container_name: nexus-redis
    command: redis-server --appendonly yes --maxmemory 100mb --maxmemory-policy allkeys-lru
    volumes:
      - redis-data:/data
    ports:
      - "6379:6379"
    networks:
      - nexus-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 5s
      retries: 3
    profiles:
      - cache

  # ─────────────────────────────────────────────────────────────
  # PROXY - Caddy (Auto-HTTPS) para producción local
  # ─────────────────────────────────────────────────────────────
  caddy:
    image: caddy:2-alpine
    container_name: nexus-caddy
    ports:
      - "80:80"
      - "443:443"
      - "443:443/udp"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy-data:/data
      - caddy-config:/config
    environment:
      - DOMAIN=localhost
    depends_on:
      - frontend
      - backend
    networks:
      - nexus-network
    profiles:
      - proxy

volumes:
  nexus-db-data:
  ollama-data:
  redis-data:
  caddy-data:
  caddy-config:

networks:
  nexus-network:
    driver: bridge
```

### 2.2 `docker-compose.prod.yml` (Producción Remota)

```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
      target: production
    container_name: nexus-backend-prod
    expose:
      - "8000"
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
      - DATABASE_URL=${DATABASE_URL}  # postgresql+asyncpg://user:pass@host:5432/db
      - CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]
      - SECRET_KEY=${SECRET_KEY}
      - ALGORITHM=HS256
      - ACCESS_TOKEN_EXPIRE_MINUTES=30
      - OLLAMA_BASE_URL=${OLLAMA_BASE_URL:-http://ollama:11434}
      - OLLAMA_DEFAULT_MODEL=qwen2:1.5b
      - PEY_SANDBOX=${PEY_SANDBOX:-false}
      - PEY_BASE_URL=${PEY_BASE_URL:-https://api.pey.mx}
      - PEY_API_KEY=${PEY_API_KEY}
      - PEY_WEBHOOK_SECRET=${PEY_WEBHOOK_SECRET}
      - PEY_WEBHOOK_PUBLIC_URL=https://api.nexus.example.com/api/v1/payments/webhooks/pey
    depends_on:
      db:
        condition: service_healthy
    networks:
      - nexus-network
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
    healthcheck:
      test: ["CMD", "wget", "-q", "--spider", "http://localhost:8000/health/ready"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  db:
    image: postgres:16-alpine
    container_name: nexus-db-prod
    environment:
      - POSTGRES_DB=nexus
      - POSTGRES_USER=nexus
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - nexus-db-data:/var/lib/postgresql/data
    networks:
      - nexus-network
    deploy:
      resources:
        limits:
          memory: 256M
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U nexus -d nexus"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Ollama solo si se habilita explícitamente
  ollama:
    image: ollama/ollama:latest
    container_name: nexus-ollama-prod
    environment:
      - OLLAMA_MODELS=/root/.ollama/models
      - OLLAMA_KEEP_ALIVE=10m
    volumes:
      - ollama-data:/root/.ollama
    networks:
      - nexus-network
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
    profiles:
      - ai
    healthcheck:
      test: ["CMD", "ollama", "list"]
      interval: 60s
      timeout: 15s
      retries: 3
      start_period: 120s

volumes:
  nexus-db-data:
  ollama-data:

networks:
  nexus-network:
    driver: bridge
```

---

## 3. Dockerfiles

### 3.1 `Dockerfile.frontend`

```dockerfile
# ─────────────────────────────────────────────────────────────
# STAGE 1: Build - Node.js + Vite
# ─────────────────────────────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /app

# Copiar package files para cache de dependencias
COPY package*.json ./
RUN npm ci --prefer-offline --no-audit --no-fund

# Copiar código fuente
COPY . .

# Build de producción
ARG VITE_API_BASE_URL=/api/v1
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
ENV VITE_USE_MOCK_DATA=false

RUN npm run build

# ─────────────────────────────────────────────────────────────
# STAGE 2: Production - Nginx
# ─────────────────────────────────────────────────────────────
FROM nginx:alpine AS production

# Copiar build
COPY --from=builder /app/dist /usr/share/nginx/html

# Configuración Nginx
COPY nginx.frontend.conf /etc/nginx/conf.d/default.conf

# Health check endpoint
RUN echo 'location /health { return 200 "healthy\n"; add_header Content-Type text/plain; }' > /etc/nginx/conf.d/health.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

### 3.2 `Dockerfile.backend`

```dockerfile
# ─────────────────────────────────────────────────────────────
# STAGE 1: Base - Python 3.11 slim
# ─────────────────────────────────────────────────────────────
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Dependencias del sistema para psycopg2, bcrypt, etc.
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ─────────────────────────────────────────────────────────────
# STAGE 2: Dependencies - Poetry install
# ─────────────────────────────────────────────────────────────
FROM base AS deps

RUN pip install --no-cache-dir poetry==1.8.3

COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction --no-ansi

# ─────────────────────────────────────────────────────────────
# STAGE 3: Development - Con hot reload
# ─────────────────────────────────────────────────────────────
FROM deps AS development

RUN poetry install --with dev --no-interaction --no-ansi

COPY backend ./backend

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ─────────────────────────────────────────────────────────────
# STAGE 4: Production - Optimizado
# ─────────────────────────────────────────────────────────────
FROM deps AS production

# Usuario no-root para seguridad
RUN addgroup --system --gid 1001 appgroup \
    && adduser --system --uid 1001 --ingroup appgroup --home /app appuser

COPY backend ./backend

# Cambiar ownership
RUN chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000

# Health check interno
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD wget -q --spider http://localhost:8000/health/ready || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
```

---

## 4. Configuración Nginx (Frontend)

### `nginx.frontend.conf`

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # Static assets caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
        access_log off;
    }

    # Health check
    location /health {
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }

    # API Proxy → Backend
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Port $server_port;
        
        # Timeouts
        proxy_connect_timeout 30s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # Buffering
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }

    # SPA fallback - todas las rutas no-API van a index.html
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

---

## 5. Configuración Caddy (Producción con Auto-HTTPS)

### `Caddyfile`

```caddyfile
# Desarrollo local
localhost {
    # Frontend
    handle_path /* {
        root * /usr/share/nginx/html
        try_files {path} {path}/ /index.html
        file_server
    }

    # API Backend
    handle /api/* {
        reverse_proxy backend:8000 {
            header_up Host {host}
            header_up X-Real-IP {remote_host}
            header_up X-Forwarded-For {remote_host}
            header_up X-Forwarded-Proto {scheme}
        }
    }
}

# Producción (descomenta y configura dominio)
# nexus.example.com {
#     tls admin@example.com
#     
#     handle_path /* {
#         root * /usr/share/nginx/html
#         try_files {path} {path}/ /index.html
#         file_server
#     }
#     
#     handle /api/* {
#         reverse_proxy backend:8000
#     }
# }
```

---

## 6. Variables de Entorno

### `.env.example` (Actualizado - Raíz del proyecto)

```bash
# ─────────────────────────────────────────────────────────────
# ENTORNO
# ─────────────────────────────────────────────────────────────
ENVIRONMENT=development          # development | production
DEBUG=true

# ─────────────────────────────────────────────────────────────
# FRONTEND (Build-time - VITE_*)
# ─────────────────────────────────────────────────────────────
VITE_API_BASE_URL=/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true

# ─────────────────────────────────────────────────────────────
# BACKEND - SEGURIDAD
# ─────────────────────────────────────────────────────────────
SECRET_KEY=                    # GENERAR: openssl rand -base64 32 (mín 32 chars)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ─────────────────────────────────────────────────────────────
# BACKEND - CORS
# ─────────────────────────────────────────────────────────────
# Desarrollo
CORS_ORIGINS=["http://localhost:8080","http://127.0.0.1:8080"]
# Producción
# CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]

# ─────────────────────────────────────────────────────────────
# BACKEND - BASE DE DATOS
# ─────────────────────────────────────────────────────────────
# Desarrollo local (PostgreSQL en Docker)
DATABASE_URL=postgresql+asyncpg://nexus:nexus@db:5432/nexus

# Producción (PostgreSQL managed - Neon, Supabase, Railway, etc.)
# DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

# ─────────────────────────────────────────────────────────────
# BACKEND - IA (OPCIONAL)
# ─────────────────────────────────────────────────────────────
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_DEFAULT_MODEL=qwen2:1.5b

# ─────────────────────────────────────────────────────────────
# BACKEND - PAGOS PEY/CoDi
# ─────────────────────────────────────────────────────────────
PEY_API_KEY=
PEY_API_SECRET=
PEY_MERCHANT_ID=
PEY_SANDBOX=true
PEY_BASE_URL=https://api.sandbox.pey.mx
PEY_WEBHOOK_SECRET=
PEY_WEBHOOK_PUBLIC_URL=http://localhost:8080/api/v1/payments/webhooks/pey

# ─────────────────────────────────────────────────────────────
# BACKEND - REDES AFILIADAS (OPCIONAL)
# ─────────────────────────────────────────────────────────────
AWIN_API_TOKEN=
AWIN_PUBLISHER_ID=
AMAZON_ASSOCIATES_TAG=
AMAZON_ACCESS_KEY=
AMAZON_SECRET_KEY=

# ─────────────────────────────────────────────────────────────
# BACKEND - WHATSAPP (OPCIONAL)
# ─────────────────────────────────────────────────────────────
WHATSAPP_API_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_VERIFY_TOKEN=

# ─────────────────────────────────────────────────────────────
# BASE DE DATOS - POSTGRESQL
# ─────────────────────────────────────────────────────────────
DB_PASSWORD=nexus
POSTGRES_DB=nexus
POSTGRES_USER=nexus
POSTGRES_PASSWORD=nexus
```

### `.env.production` (Template - NO versionar)

```bash
# COPIAR A .env EN SERVIDOR DE PRODUCCIÓN
# NUNCA COMMITEAR ESTE ARCHIVO

ENVIRONMENT=production
DEBUG=false

# GENERAR: openssl rand -base64 32
SECRET_KEY=tu-secret-key-de-32-chars-minimo-aqui

# PostgreSQL managed (Neon, Supabase, Railway, etc.)
DATABASE_URL=postgresql+asyncpg://usuario:password@host:5432/nexus

# CORS - Dominio frontend público
CORS_ORIGINS=["https://nexusecommerceia.ramrmac.workers.dev"]

# PEY Producción
PEY_SANDBOX=false
PEY_BASE_URL=https://api.pey.mx
PEY_API_KEY=sk_live_...
PEY_API_SECRET=...
PEY_MERCHANT_ID=...
PEY_WEBHOOK_SECRET=...
PEY_WEBHOOK_PUBLIC_URL=https://api.tu-dominio.com/api/v1/payments/webhooks/pey

# DB Password seguro
DB_PASSWORD=password-seguro-aqui
POSTGRES_PASSWORD=password-seguro-aqui
```

---

## 7. `.dockerignore`

```dockerignore
# Git
.git
.gitignore

# Node
node_modules
npm-debug.log*
yarn-debug.log*
yarn-error.log*
pnpm-debug.log*

# Build outputs
dist
dist-ssr
build
*.local

# Python
__pycache__
*.py[cod]
*$py.class
*.so
.pytest_cache
.coverage
htmlcov
.tox
.venv
venv
env
*.egg-info

# IDE
.vscode/*
!.vscode/extensions.json
.idea
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Env files (secretos)
.env
.env.local
.env.*.local
.env.production

# Database
*.db
*.sqlite
*.sqlite3

# Logs
logs
*.log

# Docker
Dockerfile*
docker-compose*
.dockerignore

# Docs
docs/
*.md
!README.md

# Tests
test_*.py
*_test.py
tests/

# Misc
*.tar.gz
*.zip
```

---

## 8. Health Checks

### Backend Endpoints

| Endpoint | Descripción | Uso |
|----------|-------------|-----|
| `GET /health` | Básico - app info | Load balancer |
| `GET /health/db` | DB connectivity | Readiness |
| `GET /health/ready` | DB + Ollama | Kubernetes/Compose readiness |
| `GET /health/live` | Solo proceso vivo | Liveness probe |
| `GET /health/ollama` | Estado Ollama | Monitoreo IA |

### Docker Healthcheck Commands

```bash
# Frontend (Nginx)
wget -q --spider http://localhost/health || exit 1

# Backend (FastAPI)
wget -q --spider http://localhost:8000/health/ready || exit 1

# PostgreSQL
pg_isready -U nexus -d nexus

# Ollama
ollama list

# Redis
redis-cli ping
```

---

## 9. Comunicación Inter-Servicios

| Origen | Destino | Red | Protocolo |
|--------|---------|-----|-----------|
| Frontend (Nginx) | Backend | `nexus-network` | HTTP/1.1 → `backend:8000` |
| Backend | PostgreSQL | `nexus-network` | PostgreSQL → `db:5432` |
| Backend | Ollama | `nexus-network` | HTTP → `ollama:11434` |
| Backend | Redis | `nexus-network` | Redis → `redis:6379` |
| Caddy | Frontend | `nexus-network` | HTTP → `frontend:80` |
| Caddy | Backend | `nexus-network` | HTTP → `backend:8000` |

**Regla:** Nunca usar `localhost` ni `127.0.0.1` entre contenedores. Usar nombres de servicio Docker.

---

## 10. Persistencia

| Volumen | Contenido | Backup |
|---------|-----------|--------|
| `nexus-db-data` | PostgreSQL data directory | `pg_dump` programado |
| `ollama-data` | Modelos Ollama (~2-4GB) | Opcional (re-descargable) |
| `redis-data` | Redis AOF/RDB | No crítico |
| `caddy-data` | Certificados TLS | Automático (Let's Encrypt) |
| `caddy-config` | Configuración Caddy | Versionada en repo |

---

## 11. Perfiles de Despliegue

| Perfil | Servicios | Uso |
|--------|-----------|-----|
| `default` | frontend, backend, db | Desarrollo completo |
| `--profile ai` | + ollama | Con IA local |
| `--profile cache` | + redis | Con cache/rate limit |
| `--profile proxy` | + caddy | Con HTTPS local |

**Comandos:**
```bash
# Desarrollo básico
docker-compose up -d

# Con IA
docker-compose --profile ai up -d

# Producción (sin build local)
docker-compose -f docker-compose.prod.yml up -d

# Producción con IA
docker-compose -f docker-compose.prod.yml --profile ai up -d
```

---

## 12. Migración SQLite → PostgreSQL

### Script de migración (alembic)

```bash
# En contenedor backend
alembic upgrade head

# O crear migración inicial si no existe
alembic revision --autogenerate -m "Initial migration from SQLite"
alembic upgrade head
```

### Diferencias a considerar

| Aspecto | SQLite | PostgreSQL |
|---------|--------|------------|
| UUID | TEXT | UUID nativo |
| JSON | TEXT | JSONB |
| DateTime | TEXT | TIMESTAMPTZ |
| Concurrencia | Limitada | MVCC completo |
| Conexiones | Archivo | Pool de conexiones |

**Nota:** Los models ya usan `PG_UUID` y `JSON` → compatibles con PostgreSQL.

---

## 13. Seguridad en Contenedores

- ✅ Usuario no-root en backend (`appuser:1001`)
- ✅ Read-only filesystem donde sea posible
- ✅ Secrets solo via environment variables (no en imagen)
- ✅ Health checks en todos los servicios
- ✅ Resource limits (memory/CPU)
- ✅ Networks aisladas (`nexus-network`)
- ✅ CORS restrictivo por entorno
- ✅ JWT SECRET_KEY obligatorio en producción
- ✅ HTTPS obligatorio en producción (Caddy auto-TLS)

---