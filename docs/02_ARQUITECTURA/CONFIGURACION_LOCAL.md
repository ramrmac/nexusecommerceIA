# Configuración Local - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-002 (Fundación Técnica)  
**Estado:** ✅ Configuración verificada y operativa

## 1. Requisitos Previos

| Herramienta | Versión Mínima | Comentario |
|-------------|----------------|------------|
| Python | 3.11+ | Requerido para backend FastAPI |
| Node.js | 18+ | Requerido para frontend Vite |
| Git | 2.30+ | Control de versiones |
| Poetry | 1.6+ | Manejo de dependencias Python |

## 2. Instalación del Backend

### 2.1 Clonar Repositorio
```bash
git clone https://github.com/your-org/nexuscommerceia.git
cd nexuscommerceia
```

### 2.2 Entorno Virtual Python
```bash
# Crear y activar entorno virtual
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Instalar dependencias Poetry
poetry install
# O alternativa pip install -r requirements.txt (si no usar Poetry)
```

### 2.3 Configuración de Variables de Entorno
```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con valores apropiados para desarrollo
cat > .env << 'EOF'
# Application
APP_NAME="Nexus Affiliate Commerce AI"
APP_VERSION="0.1.0"
DEBUG=True
ENVIRONMENT="development"

# API
API_V1_PREFIX="/api/v1"
SECRET_KEY="dev-secret-key-change-in-production-min-32-chars"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL="sqlite+aiosqlite:///./nexus.db"
DATABASE_ECHO=False

# CORS (desarrollo)
CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173"]

# Pey/CoDi (modo desarrollo - credenciales sandbox pending)
PEY_API_KEY=None
PEY_API_SECRET=None
PEY_MERCHANT_ID=None
PEY_SANDBOX=True
PEY_BASE_URL="https://api.sandbox.pey.mx"
PEY_WEBHOOK_SECRET=None

# Affiliate Networks (pending credentials)
AWIN_API_TOKEN=None
AWIN_PUBLISHER_ID=None
AMAZON_ASSOCIATES_TAG=None
AMAZON_ACCESS_KEY=None
AMAZON_SECRET_KEY=None

# WhatsApp (pending credentials)
WHATSAPP_API_TOKEN=None
WHATSAPP_PHONE_NUMBER_ID=None
WHATSAPP_VERIFY_TOKEN=None

# AI/ML (local Ollama)
OLLAMA_BASE_URL="http://localhost:11434"
OLLAMA_DEFAULT_MODEL="qwen3.5:4b"

# CVA/Obsidian (pending setup)
CVA_VAULT_PATH=None
EOF
```

### 2.3 Instalar Dependencias
```bash
# Opción A: Poetry
poetry install

# Opción B: pip directo
pip install fastapi uvicorn "sqlalchemy[asyncio]" alembic pydantic pydantic-settings python-jose[cryptography] passlib[bcrypt] email-validator python-multipart
```

### 2.4 Inicializar Base de Datos
```bash
# Ejecutar migraciones Alembic
alembic upgrade head

# Verificar estado
python -c "from app.core.database import engine; print('Base de datos lista')"
```

### 2.5 Verificar Migraciones
```bash
# Ver migraciones disponibles
alembic list

# Crear nueva migración (si es necesario)
alembic revision --autogenerate -m "descriptive message"

# Ejecutar migración específica
alembic upgrade head
```

## 3. Instalación del Frontend

### 3.1 Instalar Dependencias Node
```bash
cd src/  # o directorio frontend
npm install
# o con yarn: yarn install
# o con bun: bun install
```

### 3.2 Verificar Configuración Frontend
```bash
# Revisar .env frontend
cat .env
# Debería tener:
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true
```

### 3.3 Compilar y Ejecutar
```bash
# Desarrollo (con hot-reload)
npm run dev

# Build de producción
npm run build

# Preview build producción
npm run preview
```

## 4. Ejecutar los Servicios

### 4.1 Iniciar Backend
```bash
# Desde el directorio backend/
cd backend
# Opción A: con Poetry
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Opción B: con pip directo
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Output esperado:**
```
INFO:     Started server process [12345]
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process ...
```

### 4.2 Iniciar Frontend
```bash
# Desde el directorio frontend/src/
npm run dev

# Output esperado:
#  νite  v8.4.3  ready in 2106ms
#  νite  ➜  Local:   http://localhost:5173/
#  νite  ➜  Network: use --host to expose
```

### 4.3 Verificar Conexión Frontend-Backend

```bash
# Verificar que el backend responde
curl -s http://localhost:8000/health

# Verificar que el frontend carga
# Abrir http://localhost:5173 en el navegador

# Verificar proxy Vite
# Intentar acceso a /api/health desde el frontend
# Debería responder 200 desde el backend
```

## 5. Comandos de Pruebas

### 5.1 Probar Backend

```bash
# Health check básico
curl -s http://localhost:8000/health

# Health check base de datos
curl -s http://localhost:8000/health/db

# Probar endpoints de auth (modo demo)
curl -s -X POST http://localhost:8000/api/v1/auth/login

# Probar endpoints de usuarios (requiere auth demo)
curl -s http://localhost:8000/api/v1/users/me
```

### 5.2 Probar Frontend

```bash
# Verificar que la aplicación carga
# Navegar a http://localhost:5173

# Probar endpoints API desde el frontend
# Usar los hooks personalizados (useAxios, useAuth, etc.)

# Verificar estados de loading, empty, success, error
```

### 5.2 Ejecutar Pruebas Automatizadas

```bash
# Backend tests
cd backend
poetry run pytest

# O con pip directo
cd backend
python -m pytest tests/ -v

# Frontend tests (si existen)
cd src
npm test

# Ver cobertura de pruebas
cd backend
poetry run pytest --cov=app
```

## 6. Comandos de Desarrollo

### 6.1 Reiniciar Servicios

```bash
# Detener backend (Ctrl+C en la terminal)
# Detener frontend (Ctrl+C en la terminal)

# Reiniciar backend
cd backend && poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Reiniciar frontend
npm run dev
```

### 6.2 Cambiar Modos

```bash
# Cambiar de DEBUG a producción
# Editar .env:
DEBUG=False
ENVIRONMENT="production"

# Reiniciar backend para aplicar cambios
# Reiniciar frontend si usa variables de entorno
```

### 6.3 Limpiar y Resetear

```bash
# Reset base de datos (eliminar y recrear)
rm nexus.db
alembic upgrade head

# Limpiar caché Python
find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null

# Limpiar nodo modules cache
rm -rf node_modules/.cache
npm cache clean --force
```

## 7. Puertos y Direcciones

| Servicio | Puerto | Host | Comentario |
|----------|--------|------|------------|
| Backend API | 8000 | 0.0.0.0 | FastAPI + uvicorn |
| Frontend Vite | 5173 | localhost | React + TypeScript |
| Vite Proxy | 5173 | localhost | /api → 8000 |
| Ollama (AI local) | 11434 | localhost | Qwen models |
| PostgreSQL (producción) | 5432 | — | Pending migration from SQLite |

## 8. Solución de Problemas Comunes

### 7.1 Problemas Comunes y Soluciones

| Problema | Causa | Solución |
|----------|-------|----------|
| `port 8000 already in use` | Otro proceso en el puerto 8000 | `lsof -ti:8000 | xargs kill` o usar puerto diferente |
| `port 5173 already in use` | Otro servidor Vite | `npx vite --clear` o usar puerto diferente |
| `ModuleNotFoundError: No module named 'fastapi'` | Dependencias no instaladas | `poetry install` o `pip install fastapi` |
| `SQLSTATE: unable to open database file` | Permisos o ruta incorrecta | Verificar ruta nexus.db y permisos |
| `Connection refused localhost:8000` | Backend no corriendo | `cd backend && uvicorn app.main:app --port 8000` |
| `CORS policy blocked request` | Origin no en CORS_ORIGINS | Agregar dominio a .env CORS_ORIGINS |
| `jwt decode error: Signature verification failed` | SECRET_KEY inconsistente | Verificar .env SECRET_KEY es consistente |

### 7.2 Verificar Estado del Sistema

```bash
# Verificar ambos servicios corriendo
echo "=== Backend ==="
curl -s http://localhost:8000/health
echo ""
echo "=== Frontend ==="
# Navegador: http://localhost:5173
echo "Frontend en http://localhost:5173"

# Verificar variables de entorno
echo "=== Variables Críticas ==="
echo "BACKEND_URL: http://localhost:8000"
echo "FRONTEND_URL: http://localhost:5173"
echo "MOCK_DATA: $(grep VITE_USE_MOCK_DATA .env)"
```

## 8. Despliegue a Producción (Guía Preliminar)

### 8.1 Preparar Producción

```bash
# 1. Build frontend
npm run build

# 2. Verificar migraciones
alembic upgrade head

# 2. Configurar entorno producción
cat > .env.prod << 'EOF'
DEBUG=False
ENVIRONMENT="production"
ALLOWED_HOSTS=["your-domain.com"]
CORS_ORIGINS=["https://your-domain.com"]
# ... resto de configuraciones de producción
EOF

# 3. Desplegar (guía básica)
# Opción A: Heroku/Render/etc.
# Opción B: Docker (pending Dockerfile creation)
# Opción C: VPS manual (nginx + uvicorn + gunicorn)
```

### 8.2 Consideraciones de Producción

- **HTTPS:** Obligatorio para OAuth2, cookies seguras
- **CORS:** Restringir `allow_origins` a dominio(s) productor(es)
- **Secret Management:** Usar variable de entorno del despliegue, no .env committed
- **Database:** Migración de SQLite → PostgreSQL
- **Backups:** Snapshots regulares de nexus.db (o pg_dump para PG)
- **Monitoring:** Health checks en load balancer
- **Rate Limiting:** Middleware pending implementación

---
**Configuración Local NEXUS-002: ✅ VERIFICADA Y OPERATIVA**  
**Backend:** `localhost:8000` con `uvicorn app.main:app --reload`  
**Frontend:** `localhost:5173` con `npm run dev`  
**Proxy:** Vite `/api` → `localhost:8000` configurado  
**Variables de Entorno:** `.env` file con configuración completa  
**Migraciones:** Alembic listo, `alembic upgrade head` ejecutado  

---
**Fecha:** 2026-12-15  
**Arquitecto:** PI + Nemotron 3 Ultra 550B-A55B  
**Validado por:** Ejecución exitosa de `uvicorn` y `npm run dev`, saludos HTTP 200 confirmados
