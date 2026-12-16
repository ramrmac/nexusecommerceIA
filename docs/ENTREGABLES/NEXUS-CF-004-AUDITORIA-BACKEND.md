# NEXUS-CF-004 — Auditoría de Conectividad y Preparación del Backend Público

**Proyecto:** Nexus Affiliate Commerce AI  
**Fecha:** 2026-12-17  
**Rol:** Arquitecto de software y auditor técnico

---

## 1. Diagnóstico del Error

### 1.1 Error Principal
El frontend publicado en **https://nexusecommerceia.ramrmac.workers.dev** no puede realizar login ni registro porque:

1. **Variable de entorno hardcodeada**: `VITE_API_BASE_URL=http://localhost:8000/api/v1` en `.env`
2. **CORS restrictivo**: Backend FastAPI solo permite `http://localhost:5173` y `http://127.0.0.1:5173` (config.py:45)
3. **Inaccesibilidad de red**: `localhost:8000` solo existe en la máquina del desarrollador, no es accesible desde Internet

### 1.2 Flujo de Fallo
```
Usuario en workers.dev
    → Carga frontend (JS estático servido por Cloudflare)
    → Intenta POST /auth/login → http://localhost:8000/api/v1/auth/login
    → Navegador bloquea: CORS (origin https://nexusecommerceia.ramrmac.workers.dev no permitido)
    → O bien: DNS falla (localhost no resuelve en red pública)
```

### 1.3 Evidencia Técnica

**Frontend (.env):**
```bash
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

**Backend (backend/app/core/config.py:45):**
```python
CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
```

**Login Page (src/pages/Login.tsx:13):**
```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
```

---

## 2. Archivos Inspeccionados

| Archivo | Propósito | Hallazgo |
|---------|-----------|----------|
| `.env` / `.env.example` | Variables de entorno frontend | `VITE_API_BASE_URL` apuntando a localhost |
| `src/services/apiClient.ts` | Cliente Axios singleton | Usa `import.meta.env.VITE_API_BASE_URL` |
| `src/pages/Login.tsx` | Autenticación | POST directo a `${API_BASE_URL}/auth/login` |
| `backend/app/core/config.py` | Configuración Pydantic Settings | CORS_ORIGINS solo localhost, SECRET_KEY inseguro por defecto |
| `backend/app/main.py` | FastAPI app factory | CORS middleware usa `settings.CORS_ORIGINS` |
| `backend/app/api/v1/endpoints/auth.py` | Endpoints auth | `/login` (OAuth2 form), `/register` (JSON), `/me` (JWT) |
| `backend/app/services/auth.py` | JWT service | HS256, 30 min expiry, bcrypt passwords |
| `backend/app/core/database.py` | SQLAlchemy async + SQLite | `sqlite+aiosqlite:///./nexus.db` |
| `backend/app/models/user.py` | User/Workspace models | UUID PK, soft delete, roles, workspaces |
| `pyproject.toml` | Python deps | FastAPI 0.168, SQLAlchemy 2.1, Python 3.11+ |
| `vite.config.ts` | Vite config | Proxy `/api` → `localhost:8000` solo en dev |

---

## 3. Estado Actual del Backend

### 3.1 Arquitectura
- **Framework**: FastAPI 0.168 (async)
- **Base de datos**: SQLite + aiosqlite (archivo local `nexus.db`)
- **ORM**: SQLAlchemy 2.1 (async)
- **Autenticación**: JWT HS256 + OAuth2PasswordBearer
- **IA**: Ollama local (`http://localhost:11434`, modelo `qwen3.5:4b`)
- **Pagos**: PEY/CoDi (integración sandbox/production)
- **Webhooks**: Infraestructura genérica

### 3.2 Endpoints Implementados (API v1)

| Módulo | Prefijo | Endpoints Clave |
|--------|---------|-----------------|
| Auth | `/auth` | `POST /login`, `POST /register`, `GET /me` |
| Health | `/health` | `GET /`, `/db`, `/ready`, `/live`, `/ollama` |
| Market | `/market` | Nichos, análisis, productos |
| Products | `/products` | CRUD, redes afiliadas |
| Pipeline/Sales | `/sales` | Leads, campañas, landing pages |
| Payments | `/payments` | Cobros Pey/CoDi, transacciones, webhooks, conciliación |
| Analytics | `/analytics` | Overview, funnel, breakdown, export |
| Agents | `/agents` | CRUD, colaboración, toggle |
| Workflows | `/workflows` | CRUD, ejecución, graph |
| Conversations | `/conversations` | CRUD, mensajes, contactos, chatbots |
| Webhooks | `/webhooks` | Genéricos |
| Ollama | `/ollama` | Status, models, generate, chat |

### 3.3 Dependencias Críticas No Portables

| Dependencia | Problema para Cloudflare Workers |
|-------------|----------------------------------|
| **SQLite (aiosqlite)** | Sistema de archivos local, no persistente en Workers |
| **SQLAlchemy async** | Requiere runtime Python persistente |
| **Ollama (localhost:11434)** | Servicio local, no accesible desde Workers |
| **File-based sessions** | No hay sticky sessions en Workers |
| **Background tasks** | Workers tiene límites CPU/tiempo estrictos |
| **WebSockets** | No soportado nativamente en Workers Python |

### 3.4 Seguridad
- `SECRET_KEY` por defecto inseguro (`dev-secret-key-change-in-production`)
- Validador en `config.py` rechaza arranque en producción con secreto por defecto
- JWT expira a 30 min, refresh no implementado
- Passwords: bcrypt via passlib
- CORS: Solo localhost (necesita ampliación para dominio público)

---

## 4. Alternativas de Hosting Comparadas

### 4.1 Cloudflare Workers (Python via Pyodide/WASM)

| Criterio | Evaluación |
|----------|------------|
| **Compatibilidad FastAPI** | ❌ Parcial - Pyodide no soporta SQLAlchemy async, aiosqlite, bcrypt nativo |
| **SQLite** | ❌ Solo SQLite WASM (sql.js) - API distinta, no aiosqlite |
| **Ollama** | ❌ No puede conectar a localhost:11434 |
| **Límites gratis** | 100k req/día, 10ms CPU, 128MB RAM |
| **HTTPS/CORS** | ✅ Nativo |
| **Veredicto** | **NO VIABLE** para backend actual sin reescritura completa |

### 4.2 Cloudflare Containers (Beta/Private)

| Criterio | Evaluación |
|----------|------------|
| **Compatibilidad** | ✅ Docker completo - FastAPI, SQLAlchemy, SQLite, Ollama |
| **Persistencia** | ✅ Volumes montables |
| **Coste** | 💰 Beta privada, pricing no público, probable coste por vCPU/hora |
| **Ollama** | ✅ Sidecar container posible |
| **Veredicto** | **VIABLE TÉCNICAMENTE** pero no disponible públicamente aún |

### 4.3 Alternativas Gratuitas / Free Tier

| Proveedor | Python | SQLite | RAM/CPU | HTTPS | CORS | Ollama | Veredicto |
|-----------|--------|--------|---------|-------|------|--------|-----------|
| **Railway** | ✅ | ✅ | 512MB/0.5 vCPU | ✅ | ✅ | Sidecar | 🟡 Mejor opción gratuita |
| **Render** | ✅ | ✅ | 512MB/0.1 vCPU | ✅ | ✅ | Sidecar | 🟡 Buena alternativa |
| **Fly.io** | ✅ | ✅ | 256MB/1 vCPU | ✅ | ✅ | Sidecar | 🟡 Generoso free tier |
| **Koyeb** | ✅ | ✅ | 512MB/0.1 vCPU | ✅ | ✅ | Sidecar | 🟡 Simple |
| **Google Cloud Run** | ✅ | ✅ | 2 vCPU/2GB (free tier) | ✅ | ✅ | Sidecar | 🟢 Escalable |
| **Azure Container Apps** | ✅ | ✅ | 0.5 vCPU/1GB (free) | ✅ | ✅ | Sidecar | 🟢 Empresarial |
| **VPS Barato** (Hetzner, DigitalOcean) | ✅ | ✅ | Dedicado | Manual | Manual | ✅ Nativo | 🟢 Control total |

### 4.4 Comparativa Detallada Top 3

| Factor | Railway | Fly.io | Google Cloud Run |
|--------|---------|--------|------------------|
| **Despliegue** | `railway up` / GitHub | `fly deploy` / Docker | `gcloud run deploy` / Docker |
| **SQLite persistencia** | Volume mount ($) | Volume mount (free 1GB) | Cloud SQL / Filestore ($) |
| **Ollama sidecar** | ✅ Fácil | ✅ Fácil | ✅ Sidecar container |
| **Dominio custom** | ✅ Free | ✅ Free | ✅ Free |
| **Auto-sleep** | ✅ (hiberna) | ❌ Siempre activo | ✅ Scale to zero |
| **Coste 0** | $5 crédito/mes | 3 apps gratis | 2M req/mes gratis |
| **Latencia LATAM** | Media | Buena (SAO) | Buena (SCL) |

---

## 5. Arquitectura Recomendada

### 5.1 Principios
1. **Separar frontend estático (Cloudflare Workers/Pages) del backend dinámico**
2. **Backend en contenedor (Docker) en proveedor con free tier generoso**
3. **Ollama como sidecar opcional (desactivable para demo)**
4. **SQLite en volume persistente o migración a PostgreSQL managed**
4. **CORS configurado para dominio frontend público**

### 5.2 Diagrama de Arquitectura Mínima

```
┌─────────────────────────────────────────────────────────────────┐
│                      INTERNET PÚBLICO                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  FRONTEND: Cloudflare Pages / Workers                           │
│  https://nexus.ramrmac.workers.dev                              │
│  - React + Vite build estático                                  │
│  - VITE_API_BASE_URL=https://api-nexus.railway.app/api/v1      │
└─────────────────────────────────────────────────────────────────┘
                              │ HTTPS + CORS
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  BACKEND: Railway / Fly.io / Cloud Run                          │
│  https://api-nexus.railway.app/api/v1                           │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  FastAPI Container (Docker)                               │  │
│  │  - Uvicorn + FastAPI                                      │  │
│  │  - SQLAlchemy + SQLite (volume) / PostgreSQL              │  │
│  │  - JWT Auth, endpoints completos                          │  │
│  │  - CORS: allow_origins=["https://nexus.ramrmac.workers.dev"]│
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                  │
│              ┌───────────────┴───────────────┐                  │
│              ▼                               ▼                  │
│       ┌─────────────┐                ┌─────────────┐            │
│       │   SQLite    │                │   Ollama    │ (opcional)  │
│       │  (volume)   │                │  (sidecar)  │            │
│       └─────────────┘                └─────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### 5.3 Funcionalidades Operativas vs Simuladas

| Funcionalidad | Estado Backend | Requiere Servicio Externo |
|---------------|----------------|---------------------------|
| **Auth (login/register/me)** | ✅ Operativo | No |
| **Dashboard Summary** | ✅ Operativo | DB only |
| **Market Intelligence** | ⚠️ Parcial | AWIN/Amazon APIs (opcional) |
| **Products/Affiliates** | ⚠️ Parcial | Redes afiliadas APIs (opcional) |
| **Pipeline/Leads** | ✅ Operativo | DB only |
| **Campaigns/Landing** | ✅ Operativo | DB only |
| **Workflows/Agents** | ✅ Operativo | Ollama (para ejecución IA) |
| **Conversations/Chat** | ✅ Operativo | WhatsApp/Ollama (opcional) |
| **Payments Pey/CoDi** | ⚠️ Sandbox | PEY API keys |
| **Analytics/Reports** | ✅ Operativo | DB only |
| **Webhooks** | ✅ Operativo | Endpoint público accesible |

---

## 6. Riesgos y Limitaciones

### 6.1 Riesgos Técnicos

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| **SQLite en volumen efímero** | Pérdida de datos al redeploy | Usar PostgreSQL managed (Neon, Supabase free tier) o volume persistente |
| **Ollama sidecar consume RAM** | OOM en free tiers (512MB) | Desactivar por defecto, modelo cuantizado pequeño (qwen2:1.5b) |
| **CORS mal configurado** | Bloqueo total frontend | Validar `allow_origins` con dominio exacto + `allow_credentials=True` |
| **JWT SECRET_KEY por defecto** | Vulnerabilidad crítica | Generar secreto 32+ chars, rotar en producción |
| **Rate limiting ausente** | Abuso / DoS | Añadir slowapi o middleware rate limit |
| **HTTPS en backend** | Requerido para cookies secure | Proxy inverso (Caddy, Traefik) o cert-manager |

### 6.2 Limitaciones del Free Tier

| Recurso | Límite Típico | Impacto Nexus |
|---------|---------------|---------------|
| **RAM** | 512 MB - 1 GB | Ollama + FastAPI + SQLite compiten |
| **CPU** | 0.1 - 0.5 vCPU | Workflows/IA lentos |
| **Storage** | 1-10 GB efímero | SQLite OK, logs rotar |
| **Requests** | 100k-2M/mes | Suficiente para demo/jueces |
| **Sleep/hibernación** | 5-30 min inactividad | Cold start 10-30s primera request |

---

## 7. Plan de Implementación por Etapas

### Fase 1: Preparación Backend (1-2 horas)
- [ ] Crear `Dockerfile` multi-stage para FastAPI
- [ ] Configurar `docker-compose.yml` con FastAPI + SQLite volume + Ollama (opcional)
- [ ] Variables de entorno producción: `SECRET_KEY`, `CORS_ORIGINS`, `DATABASE_URL`, `OLLAMA_BASE_URL`
- [ ] Migración opcional: SQLite → PostgreSQL (Neon free tier)
- [ ] Health checks `/health/ready` para orquestador

### Fase 2: Despliegue Backend (30 min)
- [ ] Crear cuenta Railway/Fly.io/Cloud Run
- [ ] Conectar repo GitHub → auto-deploy
- [ ] Configurar variables de entorno en dashboard
- [ ] Verificar `/health`, `/health/ready`, `/auth/login` funcionan
- [ ] Obtener URL pública backend (ej: `https://api-nexus.railway.app`)

### Fase 3: Configuración Frontend (15 min)
- [ ] Actualizar `.env.production`: `VITE_API_BASE_URL=https://api-nexus.railway.app/api/v1`
- [ ] Build: `npm run build` → `dist/`
- [ ] Deploy a Cloudflare Pages (conectar repo, build command: `npm run build`, output: `dist`)

### Fase 4: Validación End-to-End (30 min)
- [ ] Abrir `https://nexus.ramrmac.workers.dev`
- [ ] Registrar usuario nuevo → verificar JWT en localStorage
- [ ] Login con usuario existente
- [ ] Navegar Dashboard, Pipeline, Analytics
- [ ] Verificar CORS headers en Network tab

### Fase 5: Hardening (Opcional, Post-Demo)
- [ ] Rate limiting + helmet headers
- [ ] PostgreSQL managed (Neon/Supabase)
- [ ] Refresh tokens + httpOnly cookies
- [ ] Monitoring (Sentry, Logtail)
- [ ] CI/CD pipeline con tests

---

## 8. Clasificación Final

**REQUIERE_DECISION_ARQUITECTONICA**

### Justificación:
1. **Backend NO está publicado** - Solo existe localmente en `localhost:8000`
2. **Cloudflare Workers NO puede ejecutar el backend actual** - Incompatibilidad fundamental (SQLite, SQLAlchemy async, Ollama, Python runtime)
3. **Decisión requerida**: Elegir proveedor de contenedores (Railway, Fly.io, Cloud Run, VPS) antes de poder validar conectividad real
4. **Frontend SÍ está publicado** - Pero apunta a backend inexistente públicamente

### Próximo Paso Obligatorio:
> **Desplegar backend en contenedor** (Railway/Fly.io/Cloud Run) y actualizar `VITE_API_BASE_URL` en frontend antes de declarar conectividad funcional.

---

## Apéndice: Comandos de Referencia

### Dockerfile (Backend)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir poetry && poetry config virtualenvs.create false
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-dev --no-interaction
COPY backend ./backend
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### docker-compose.yml (Local Dev + Ollama)
```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=sqlite+aiosqlite:///./data/nexus.db
      - OLLAMA_BASE_URL=http://ollama:11434
      - CORS_ORIGINS=["https://nexus.ramrmac.workers.dev","http://localhost:5173"]
      - SECRET_KEY=${SECRET_KEY}
      - ENVIRONMENT=production
    volumes:
      - nexus_data:/app/data
    depends_on: [ollama]
  
  ollama:
    image: ollama/ollama:latest
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        limits:
          memory: 2G

volumes:
  nexus_data:
  ollama_data:
```

### Variables de Entorno Producción (Backend)
```bash
SECRET_KEY=generar-con-openssl-rand-base64-32
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=sqlite+aiosqlite:///./data/nexus.db
CORS_ORIGINS=["https://nexus.ramrmac.workers.dev"]
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_DEFAULT_MODEL=qwen2:1.5b
PEY_API_KEY=sk_live_...
PEY_SANDBOX=false
```

### Variables de Entorno Producción (Frontend)
```bash
VITE_API_BASE_URL=https://api-nexus.railway.app/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true
```

---

**Fin del Informe NEXUS-CF-004**