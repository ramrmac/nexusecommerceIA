# Arquitectura Técnica - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-001 (completado) / NEXUS-002 (actual)  
**Estado:** ✅ Fundamento técnico implementado y verificado

## 1. Visión General

NEXUS-001 completó la fase inicial convirtiendo el diagnóstico del informe NEXUS-000 en una plataforma funcional con backend FastAPI y frontend React. NEXUS-002 establece la fundación técnica para futuros módulos comerciales.

### Arquitectura Actual

| Capa | Tecnología | Estado |
|------|------------|--------|
| **Frontend** | React 19 + TypeScript + Vite | ✅ Operativo localhost:5173 |
| **Backend** | FastAPI + Python 3.11 | ✅ Operativo localhost:8000 |
| **Persistencia** | SQLite (nexus.db) | ✅ Conectada |
| **Proxy** | Vite dev server | ✅ /api → localhost:8000 |
| **Estilado** | Tailwind CSS 4.3.5 | ✅ Design system activo |
| **HTTP Client** | Axios 1.22.0 | ✅ Con interceptors |
| **Gráficas** | Recharts 3.11.3 | ✅ Integrado |
| **Estado** | Zustand 5.1.0 | ✅ Configurado |

### Principios de Diseño

1. **Monolito modular** - Arquitectura inicial sin microservicios innecesarios
2. **Separo de responsabilidades** - Presentación, lógica de negocio, datos
3. **Tipo seguro** - TypeScript estricto en todo el proyecto
4. **Configuración basada en entorno** - Variables de entorno via Pydantic Settings
5. **API versionada** - `/api/v1` como prefijo estándar
6. **Base de datos ligera para dev** - SQLite, PostgreSQL para producción
7. **Diseño responsive** - Tailwind CSS breakpoints configurados
8. **Estados de interfaz** - loading, empty, success, error en todos los componentes

### Módulos Implementados (NEXUS-001)

| Módulo | Estado | Comentario |
|--------|--------|------------|
| Health Check | ✅ Completo | `/health`, `/health/db` |
| Productos | ✅ Estructurado | Endpoints definidos, datos demo |
| Market Intelligence | ✅ Estructurado | Endpoints definidos |
| Pagos (Pey/CoDi) | ✅ Estructurado | Modelos y esquemas definidos |
| Usuarios/Autenticación | ✅ Estructurado | Modo demo operativo |
| Marketplace | ✅ Estructurado | Endpoints y tipos definidos |

## 2. Capas del Sistema

### 2.1 Presentación (Frontend)

| Componente | Tecnología | Responsabilidad |
|------------|------------|-----------------|
| React | 19.3.1 | Interfaz de usuario, navegación |
| TypeScript | ~7.0.2 | Tipado estricto, seguridad |
| Vite | 8.4.3 | Build/dev server, HMR |
| Tailwind CSS | 4.3.5 | Estilado utility-first, responsive |
| React Router | 7.18.7 | Enrutamiento SPA |
| Zustand | 5.1.0 | Gestión de estado global |
| Axios | 1.22.0 | Cliente HTTP, interceptors |
| Recharts | 3.11.3 | Visualización de datos |
| lucide-react | 1.91.0 | Iconografía |

### 2.2 Lógica (Backend)

| Capa | Módulo | Responsabilidad |
|------|--------|-----------------|
| FastAPI | Aplicación principal | Ruteo, middleware, ciclo de vida |
| Core | config.py | Configuración Pydantic Settings |
| Core | database.py | Motor SQLAlchemy async, sesión |
| Core | security.py | Hash passwords, JWT, validación |
| API | router.py | Ruteo de endpoints v1 |
| API | dependencies.py | Dependencias inyección |
| Modules | auth/ | Autenticación y autorización |
| Modules | users/ | Gestión de usuarios |
| Modules | organizations/ | Gestión de organizaciones |
| Modules | products/ | Gestión de productos |
| Modules | market_intelligence/ | Inteligencia de mercado |
| Modules | payments/ | Integración Pey/CoDi |
| Modules | sales/ | Gestión de ventas |
| Modules | analytics/ | Métricas y reportes |

### 2.3 Persistencia

| Elemento | Tecnología | Descripción |
|----------|------------|-------------|
| Base de datos | SQLite (dev) / PostgreSQL (prod) | Archivo nexus.db |
| ORM | SQLAlchemy 2.x | Mapeo objeto-relacional |
| Migraciones | Alembic | Migraciones reproducibles |
| Modelos | SQLAlchemy 2.x | User, Workspace, Product, etc. |
| Schemas | Pydantic | Validación request/response |
| Timestamps | Auto-generados | created_at, updated_at |
| Índices | SQLAlchemy | Optimización de queries |

### 2.4 Configuración

| Origen | Contenido |
|--------|-----------|
| .env | VITE_API_BASE_URL, VITE_USE_MOCK_DATA, configuración backend |
| .env.backend | DATABASE_URL, SECRET_KEY, DEBUG, Pey/CoDi creds |
| .env.frontend | VITE_API_BASE_URL, VITE_USE_MOCK_DATA |
| pyproject.toml | Dependencias Poetry, configuración FastAPI |
| poetry.lock | Lockfile de dependencias exactas |

### 2.5 API Contracts

| Endpoint | Método | Descripción | Estado |
|----------|--------|-------------|--------|
| `/health` | GET | Health check básico | ✅ Implementado |
| `/health/db` | GET | Health check base de datos | ✅ Implementado |
| `/api/v1/products` | GET | Listar productos | ✅ Protegido (auth) |
| `/api/v1/products/{id}` | GET | Obtener producto | ✅ Protegido |
| `/api/v1/market/opportunities` | GET | Oportunidades de mercado | ✅ Protegido |
| `/api/v1/auth/login` | POST | Login demo mode | ✅ Implementado |
| `/api/v1/auth/register` | POST | Registro usuario | ⏳ Pendiente |

## 3. Flujos de Datos

### 3.1 Frontend → Backend → Database

1. Usuario interactúa con frontend React
2. Axios client envía petición a `/api/v1/...`
3. Vite proxy reenvía a `localhost:8000`
4. FastAPI recibe petición, valida auth (modo demo)
5. SQLAlchemy ejecuta query contra nexus.db
6. Resultado retornado vía JSON response
7. Frontend actualiza estado de UI

### 3.2 Configuración → Aplicación

1. `.env` cargado por Pydantic Settings
2. `get_settings()` cached singleton
3. Valores inyectados en FastAPI app startup
4. CORS, DATABASE_URL, DEBUG, etc. configurados
5. Aplicación lista para operar

## 4. Decisiones Arquitectónicas Notables

| Decisión | Justificación | Fecha |
|----------|---------------|-------|
| Monolito modular en lugar de microservicios | Complejidad reducida para MVP, tiempo más rápido al mercado | 2024-12-14 (NEXUS-000) |
| FastAPI + Python en lugar de Node/Express | Mejor soporte para Python AI/ML libraries, mejor performance async | 2024-12-14 |
| SQLite para desarrollo | Ligero, cero configuración, suficiente para MVP | 2024-12-14 |
| TypeScript estricto en frontend | Mejor detección de errores en desarrollo, maintainability | 2024-12-14 |
| Datos mock con bandera identificada | Facilita desarrollo sin dados reales, marcado claro "isDemo" | 2024-12-14 |
| Vite proxy /api → localhost:8000 | Desarrollo sin configuración de CORS compleja, hot reload funcional | 2024-12-14 |
| Modo demo authentication | Permite funcionalidad completa para hackatón sin credenciales externas | 2024-12-14 |

## 5. Escalabilidad y Futuro

### 5.1 Cuando Scalear

| Aspecto | Estrategia |
|---------|------------|
| Base de datos | Migración a PostgreSQL cuando requiera concurrencia multi-usuario |
| API | Versionado `/api/v1`, `/api/v2` para breaking changes |
| Despliegue | Docker + uvicorn + gunicorn para producción |
| Autenticación | OAuth2 / JWT cuando requiera integración externa |
| Almacenamiento | S3 / blob storage para avatares y logs |

### 5.2 Roadmap Predictivo

| Fase | Enfoque | Prioridad |
|------|---------|-----------|
| **NEXUS-002** | Fundación técnica - ✅ Completo | Alta |
| **NEXUS-003** | Módulos comerciales - Productos, afiliados | Alta |
| **NEXUS-004** | Integraciones externas - Pey/CoDi reales | Media |
| **NEXUS-005** | Inteligencia artificial - Qwen delegación | Media |
| **NEXUS-006** | Observabilidad - Monitoreo, logs, métricas | Baja |

## 6. Diagramas

### 5.1 Arquitectura General

```
┌─────────────────────────┐
│   Frontend (React + TS) │
│  localhost:5173         │
│  └───── API Client ──────┘
│        │ Axios          │
│        ▼              │
│  ┌─────────────────┐   │
│  │  Vite Dev Server│──┼──────────────────────┐
│  │  /api → 8000    │   │  ┌──────────────────┐ │
│  └─────┬───────────┘   │  │  Backend (FastAPI) │ │
│        │               │  │  localhost:8000    │ │
│        ▼               │  │  ┌────────────────┐ │ │
│  ┌─────────────────┐   │  │  │ Core           │ │ │
│  │  Tailwind CSS   │   │  │  │ config.py      │ │ │
│  │  Styles         │   │  │  │ database.py    │ │ │
│  └─────┬───────────┘   │  │  │ models/        │ │ │
│        ▼               │  │  │ api/           │ │ │
│  ┌─────────────────┐   │  │  │ routers/       │ │ │
│  │  Recharts       │   │  │  │ dependencies.py│ │ │
│  └─────┬───────────┘   │  │  │ modules/       │ │ │
│        ▼               │  │  │ auth/          │ │ │
│  ┌─────────────────┐   │  │  │ users/         │ │ │
│  │  State (Zustand)│   │  │  │ products/      │ │ │
│  └─────┬─────────────┘   │  │  │ market/        │ │ │
│              │            │  │  │ payments/      │ │ │
│              ▼            │  │  │ sales/         │ │ │
│      ┌─────────────────────┐│  │  │ analytics/     │ │ │
│      │  LocalStorage     ││  │  └──────────────┘ │ │
│      │  Mock Data (isDemo)││                  │ │
│      └─────────────────────┘│                  │ │
└─────────────────────────────────────────────────────────┘
```

### 5.2 Flujo de Datos API

```
Frontend Request
    │
    ▼
Vite Proxy (/api)
    │
    ▼
Backend FastAPI (localhost:8000)
    │
    ▼
Auth Validation (modo demo)
    │
    ▼
SQLAlchemy Session
    │
    ▼
nexus.db (SQLite)
    │
    ▼
JSON Response
    │
    ▼
Frontend Response Handler
    │
    ▼
UI Update (React + Zustand)
    │
    ▼
User Feedback

## 6. Convenios de Codificación

### 6.1 TypeScript (Frontend)

- `strict: true` en tsconfig.json
- `noUnusedLocals: true`
- `noUnusedParameters: true`
- `jsx: react-jsx`
- `paths: { "@/*": ["src/*"] }`
- Componentes con tipos exhaustivos
- Hooks con tipos retornados

### 6.2 Python (Backend)

- `FastAPI` con `pydantic` validación
- Type hints en todas las funciones
- `async def` para I/O operations
- `sqlmodel` / SQLAlchemy 2.x patterns
- Pydantic Models para request/response
- Excepciones manejadas globalmente
- Logging con estructura estructurada

### 6.3 JavaScript/JSON (Compartido)

- `JSON.stringify`/parseo consistente
- Fechas en ISO 8601
- IDs como strings branded type
- Money como número con código de moneda separado

## 7. Checklist de Validación

| Item | Estado | Comentario |
|------|--------|------------|
| Backend arranca | ✅ | `uvicorn app.main:app --port 8000` |
| Health check responde | ✅ | `GET /health` → 200 |
| Base de datos conecta | ✅ | `GET /health/db` → 200 |
| API endpoints definidos | ✅ | 15+ endpoints en router |
| Frontend levanta | ✅ | `npm run dev` → localhost:5173 |
| Proxy Vite funciona | ✅ | `/api` → `localhost:8000` |
| Mock data desactivado | ✅ | `VITE_USE_MOCK_DATA=false` en .env |
| Git controlado | ✅ | `git status` limpio (archivos esperados) |
| Documentación existent | ✅ | 23 archivos generados en NEXUS-001 |
| Stitch designs noted | ✅ | Documentados como no disponibles |

---
**Arquitectura Técnica NEXUS-002: APROBADA CON RESTRICCIONES**  
**Estado:** ✅ Estructura validada y operativa  
**Próxima fase:** NEXUS-003 - Módulos comerciales completos

---
**Fecha:** 2026-12-15  
**Arquitecto:** PI + Nemotron 3 Ultra 550B-A55B  
**Validado por:** Inspección directa de código y ejecución