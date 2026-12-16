# NEXUS-CF-005 — Fase 0: Inventario y Descubrimiento del Repositorio

**Fecha:** 2026-12-17  
**Proyecto:** Nexus Affiliate Commerce AI

---

## 1. Raíz Real del Repositorio

```
I:/PROYECTOS/nexuscommerceIA/
├── .env                    # Variables de entorno desarrollo (contiene secretos reales)
├── .env.example            # Plantilla sin secretos
├── .gitignore
├── package.json            # Frontend dependencies
├── pyproject.toml          # Backend dependencies (Poetry)
├── poetry.lock
├── vite.config.ts          # Configuración Vite + proxy dev
├── tsconfig.json           # TypeScript config
├── src/                    # FRONTEND - React + TypeScript + Vite
├── backend/                # BACKEND - FastAPI + SQLAlchemy
├── public/                 # Assets estáticos
├── dist/                   # Build de producción (generado)
├── docs/                   # Documentación
└── node_modules/           # Dependencias frontend (no versionado)
```

---

## 2. Carpeta Frontend: `src/`

**Tecnologías:**
- React 19.3.1
- TypeScript 7.0.2
- Vite 8.4.3
- React Router DOM 7.18.7
- Tailwind CSS 4.3.5 (via @tailwindcss/vite)
- Recharts 3.11.3
- Axios 1.22.0
- Zustand 5.1.0
- date-fns 4.4.0
- lucide-react 1.91.0

**Estructura clave:**
```
src/
├── main.tsx                    # Entry point
├── App.tsx                     # App root + routing
├── pages/
│   ├── Login.tsx               # Auth page (usa VITE_API_BASE_URL)
│   ├── Dashboard.tsx
│   ├── Payments.tsx
│   ├── Products.tsx
│   ├── Research.tsx
│   ├── Campaigns.tsx
│   ├── Leads.tsx
│   ├── Workflows.tsx
│   ├── Analytics.tsx
│   └── Settings.tsx
├── components/
│   ├── ui/                     # Componentes base (Button, DataTable, StatusBadge, etc.)
│   ├── charts/                 # Gráficos Recharts
│   └── layout/                 # Layout, Sidebar, Header
├── services/
│   └── apiClient.ts            # Cliente Axios singleton (baseURL = VITE_API_BASE_URL)
├── utils/formatters.ts         # Formateo moneda, fechas
├── types/index.ts              # Tipos TypeScript compartidos
└── hooks/                      # Custom hooks
```

**Variables de entorno frontend (.env):**
```bash
VITE_API_BASE_URL=http://localhost:8000/api/v1    # ⚠️ Hardcoded localhost
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true

# PEY API (en frontend, debería estar solo en backend)
PEY_API_KEY=sk_live_oq-iYyhrHAVzwHnkEzwPX8LaU2uru6I_
PEY_BASE_URL=https://api.pey.mx
```

**Build config (vite.config.ts):**
```typescript
server: {
  port: 5173,
  proxy: {
    '/api': { target: 'http://localhost:8000', changeOrigin: true }
  }
}
```

---

## 3. Carpeta Backend: `backend/`

**Tecnologías:**
- Python 3.11+
- FastAPI 0.168.x
- Uvicorn 0.57.x
- SQLAlchemy 2.1.x (async) + aiosqlite
- Alembic 1.20.x (migraciones)
- Pydantic 2.14.x + pydantic-settings 2.16.x
- python-jose 3.5.x (JWT)
- passlib + bcrypt (password hashing)
- httpx 0.29.x (HTTP client para Ollama/PEY)

**Estructura clave:**
```
backend/
├── app/
│   ├── main.py                 # FastAPI app factory + CORS + lifespan
│   ├── core/
│   │   ├── config.py           # Settings (Pydantic BaseSettings)
│   │   └── database.py         # SQLAlchemy async engine + session
│   ├── models/                 # SQLAlchemy models (User, Workspace, etc.)
│   ├── api/v1/
│   │   ├── router.py           # Router principal con 13 submódulos
│   │   └── endpoints/          # 14 archivos de endpoints
│   ├── services/               # Auth, Ollama, Agent service, etc.
│   └── integrations/           # Pey adapter
├── migrations/                 # Alembic migrations
├── nexus.db                    # SQLite database (651 MB!)
├── test_*.py                   # Scripts de prueba
└── tests/                      # Pytest tests
```

**Endpoints API v1 (13 módulos):**
| Módulo | Prefijo | Endpoints principales |
|--------|---------|----------------------|
| Auth | `/auth` | POST /login, POST /register, GET /me |
| Health | `/health` | GET /, /db, /ready, /live, /ollama |
| Agents | `/agents` | CRUD, collaboration graph, toggle |
| Market | `/market` | Nichos, análisis, productos |
| Products | `/products` | CRUD, redes afiliadas |
| Sales | `/sales` | Leads, campañas, landing pages |
| Payments | `/payments` | Cobros Pey/CoDi, transacciones, webhooks |
| Analytics | `/analytics` | Overview, funnel, breakdown, export |
| Ollama | `/ollama` | Status, models, generate, chat |
| Workflows | `/workflows` | CRUD, ejecución, graph |
| Conversations | `/conversations` | CRUD, mensajes, contactos, chatbots |
| Webhooks | `/webhooks` | Genéricos |
| Approvals | `/approvals` | Aprobaciones |

**Configuración crítica (config.py):**
```python
# CORS - Solo localhost
CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

# Database - SQLite local
DATABASE_URL: str = "sqlite+aiosqlite:///./nexus.db"

# JWT
SECRET_KEY: str = "dev-secret-key-change-in-production"  # ⚠️ Inseguro
ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

# Ollama - Localhost
OLLAMA_BASE_URL: str = "http://localhost:11434"
OLLAMA_DEFAULT_MODEL: str = "qwen3.5:4b"

# PEY/CoDi
PEY_SANDBOX: bool = True
PEY_BASE_URL: str = "https://api.sandbox.pey.mx"
```

**Validación producción:**
```python
# Bloquea arranque si SECRET_KEY es el default en ENVIRONMENT=production
if self.ENVIRONMENT == "production" and self.SECRET_KEY == default_secret:
    raise ValueError("SECRET_KEY inseguro en producción")
```

---

## 4. Base de Datos

**Actual:** SQLite + aiosqlite (`nexus.db` - 651 MB)
- Archivo local en `backend/nexus.db`
- Tablas: users, workspaces, api_keys + todas las de negocio
- UUID primary keys (PostgreSQL dialect)
- Timestamps con timezone
- Soft delete mixin
- JSON columns para settings, permissions, scopes

**Migración a PostgreSQL requerida para producción:**
- SQLAlchemy models usan `PG_UUID` dialect
- JSON columns compatibles
- Necesita `asyncpg` driver

---

## 5. Dependencias Externas Identificadas

| Servicio | Tipo | Configuración | Estado |
|----------|------|---------------|--------|
| **Ollama** | IA Local | `OLLAMA_BASE_URL=http://localhost:11434` | ⚠️ Requiere sidecar |
| **PEY/CoDi** | Pagos | `PEY_API_KEY`, `PEY_BASE_URL` | Sandbox configurado |
| **AWIN** | Afiliados | `AWIN_API_TOKEN`, `AWIN_PUBLISHER_ID` | No configurado |
| **Amazon Associates** | Afiliados | `AMAZON_ASSOCIATES_TAG`, keys | No configurado |
| **WhatsApp** | Chat | `WHATSAPP_API_TOKEN`, phone ID | No configurado |

---

## 6. Configuración Cloudflare (Frontend Actual)

**URL publicada:** `https://nexusecommerceia.ramrmac.workers.dev`

**No encontrado en repo:**
- `wrangler.toml` / `wrangler.json`
- Configuración Cloudflare Workers/Pages
- Scripts de deploy

**Inferencia:** Deploy manual o via dashboard Cloudflare Pages conectado a repo GitHub.

**Problema:** Frontend apunta a `VITE_API_BASE_URL=http://localhost:8000/api/v1` → No funciona en producción.

---

## 7. Funcionalidades Simuladas vs Reales

| Módulo | Backend Real | Frontend | Simulado |
|--------|--------------|----------|----------|
| Auth (login/register) | ✅ JWT completo | ✅ | No |
| Dashboard Summary | ✅ | ✅ | Parcial (mock data) |
| Market Intelligence | ✅ Endpoints | ✅ | Datos mock |
| Products/Affiliates | ✅ Endpoints | ✅ | Redes afiliadas mock |
| Pipeline/Leads | ✅ Endpoints | ✅ | No |
| Campaigns/Landing | ✅ Endpoints | ✅ | No |
| Workflows/Agents | ✅ Endpoints | ✅ | Ejecución IA mock |
| Conversations/Chat | ✅ Endpoints | ✅ | WhatsApp/Ollama mock |
| Payments Pey/CoDi | ✅ Endpoints | ✅ | Sandbox mode |
| Analytics/Reports | ✅ Endpoints | ✅ | Datos mock |
| Webhooks | ✅ Infraestructura | ⚠️ | Endpoint genérico |

---

## 8. Puntos de Integración Críticos

1. **Frontend → Backend:** `VITE_API_BASE_URL` + `/api/v1/*` endpoints
2. **Auth Flow:** Login (form-urlencoded) → JWT → localStorage → Axios interceptor
3. **CORS:** Backend debe permitir origen del frontend público
4. **Database:** SQLite local → PostgreSQL persistente en volumen
5. **Ollama:** Servicio separado → Sidecar container o API externa
6. **PEY Webhooks:** Necesita URL pública accesible (`PEY_WEBHOOK_PUBLIC_URL`)
6. **Static Assets:** Frontend build → Nginx/Caddy → Servido en `/`

---

## 9. Archivos de Configuración a Crear/Modificar

**Nuevos (Docker):**
- `Dockerfile.frontend`
- `Dockerfile.backend`
- `docker-compose.yml`
- `docker-compose.prod.yml`
- `nginx.conf` / `Caddyfile`
- `.dockerignore`
- `.env.example` (actualizado)
- `.env.production` (template)

**Modificar existentes:**
- `vite.config.ts` → build config producción
- `src/services/apiClient.ts` → baseURL relativa `/api/v1`
- `src/pages/Login.tsx` → usar API_BASE_URL relativa
- `backend/app/core/config.py` → CORS dinámico, DATABASE_URL PostgreSQL
- `backend/app/main.py` → health checks robustos

---

## 10. Resumen de Decisiones Pendientes

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Hosting backend** | Railway, Fly.io, Cloud Run, Render, VPS | Railway (free tier simple) |
| **Database** | SQLite volume, PostgreSQL managed (Neon/Supabase) | PostgreSQL (Neon free tier) |
| **Ollama** | Sidecar (RAM alto), API externa (HF, OpenRouter), Desactivado | Opcional/Desactivado para demo |
| **Proxy** | Nginx, Caddy | Caddy (auto-HTTPS) |
| **Dominio** | Mantener workers.dev, Dominio propio | workers.dev como frontend + backend en subdominio |
| **CI/CD** | GitHub Actions, Railway auto-deploy | Railway auto-deploy + GH Actions para frontend |

---