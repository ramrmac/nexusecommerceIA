#!/usr/bin/env bash
# =====================================================================
# NEXUS-CF — Validación runtime y deploy a Cloudflare Workers
# Ejecutar en terminal local con: uv, wrangler autenticado, npm
# =====================================================================

set -euo pipefail

PROJECT_DIR="I:/PROYECTOS/nexuscommerceIA"
cd "$PROJECT_DIR"

echo "=========================================="
echo "NEXUS-CF VALIDACIÓN Y DESPLIEGUE"
echo "=========================================="

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_ok() { echo -e "${GREEN}✅ $1${NC}"; }
log_fail() { echo -e "${RED}❌ $1${NC}"; }
log_info() { echo -e "${YELLOW}⏳ $1${NC}"; }

# ---------------------------------------------------------------------
# 1. LOCKFILE Y LIMPIEZA
# ---------------------------------------------------------------------
log_info "1/8 Generando uv.lock y limpiando poetry.lock..."
rm -f poetry.lock
uv lock --project pyproject.toml
[[ -f uv.lock ]] && log_ok "uv.lock generado" || { log_fail "uv.lock no creado"; exit 1; }

# ---------------------------------------------------------------------
# 2. BUILD FRONTEND
# ---------------------------------------------------------------------
log_info "2/8 Build frontend (npm ci + vite build)..."
npm ci
VITE_API_BASE_URL=/api/v1 npm run build
[[ -f dist/index.html ]] && log_ok "Frontend build OK" || { log_fail "dist/index.html no encontrado"; exit 1; }

# Verificar sin localhost
if grep -r "localhost" dist/ >/dev/null 2>&1; then
    log_fail "Prueba C: Hay referencias a localhost en dist/"
    grep -r "localhost" dist/
    exit 1
else
    log_ok "Prueba C: Sin localhost en build"
fi

# ---------------------------------------------------------------------
# 3. BUILD PYTHON WORKER
# ---------------------------------------------------------------------
log_info "3/8 Instalando pywrangler y building Worker..."
uv pip install pywrangler
uv run pywrangler build --config wrangler.toml
[[ -f .pywrangler/worker.js ]] && log_ok "Worker build OK" || { log_fail "Worker build falló"; exit 1; }

# ---------------------------------------------------------------------
# 4. PRUEBA A: SDK workers-py
# ---------------------------------------------------------------------
log_info "4/8 Prueba A: Importando workers.asgi..."
if uv run python -c "
from workers import asgi
import workers
assert hasattr(asgi, 'entrypoint'), 'asgi.entrypoint no existe'
assert workers.__version__ >= '1.95', f'Version {workers.__version__} < 1.95'
print(f'workers-py version: {workers.__version__}')
" 2>&1; then
    log_ok "Prueba A: workers.asgi OK (version $(uv run python -c 'import workers; print(workers.__version__)'))"
else
    log_fail "Prueba A FALLÓ: workers.asgi no importable o version < 1.95"
    exit 1
fi

# ---------------------------------------------------------------------
# 5. PRUEBA B: FastAPI + ASGI Entrypoint
# ---------------------------------------------------------------------
log_info "5/8 Prueba B: FastAPI + ASGI entrypoint..."
if uv run python -c "
import sys
sys.path.insert(0, 'backend')
from backend.app.main import create_app
from workers_entry import Default

app = create_app()
routes = [r.path for r in app.routes]
assert '/health' in routes, 'Falta /health'
assert '/health/db' in routes, 'Falta /health/db'
api_routes = sum(1 for r in routes if r.startswith('/api/v1'))
assert api_routes > 0, 'No hay rutas /api/v1'
print(f'FastAPI: {app.title}')
print(f'Rutas totales: {len(routes)}')
print(f'Rutas /api/v1: {api_routes}')
print(f'ASGI Default type: {type(Default)}')
" 2>&1; then
    log_ok "Prueba B: FastAPI + ASGI OK"
else
    log_fail "Prueba B FALLÓ: FastAPI o ASGI entrypoint"
    exit 1
fi

# ---------------------------------------------------------------------
# 6. RESUMEN PRE-DEPLOY
# ---------------------------------------------------------------------
echo ""
echo "=========================================="
echo -e "${GREEN}TODAS LAS PRUEBAS LOCALES PASARON (A, B, C)${NC}"
echo "=========================================="
echo ""
echo "Próximos pasos:"
echo "  1. Deploy a STAGING:  ./validar_y_desplegar.sh --deploy staging"
echo "  2. Validar staging:   curl https://staging.nexusecommerceia.ramrmac.workers.dev/health"
echo "  3. Deploy a PROD:     ./validar_y_desplegar.sh --deploy production"
echo ""

# ---------------------------------------------------------------------
# 7. DEPLOY OPCIONAL
# ---------------------------------------------------------------------
DEPLOY_FLAG="${1:-}"
DEPLOY_ENV="${2:-}"

if [[ "$DEPLOY_FLAG" == "--deploy" ]]; then
    TARGET="${DEPLOY_ENV:-staging}"
    log_info "7/8 Deploy a $TARGET..."
    uv run pywrangler deploy --config wrangler.toml --env "$TARGET"
    log_ok "Deploy a $TARGET completado"
    
    log_info "8/8 Validando deploy..."
    URL="https://${TARGET}.nexusecommerceia.ramrmac.workers.dev"
    if [[ "$TARGET" == "production" ]]; then
        URL="https://nexusecommerceia.ramrmac.workers.dev"
    fi
    
    sleep 5
    for endpoint in "/health" "/health/db" "/api/v1/health"; do
        if curl -sf "$URL$endpoint" >/dev/null; then
            log_ok "  $endpoint -> 200 OK"
        else
            log_fail "  $endpoint -> FALLO"
        fi
    done
    
    # Test SPA fallback
    if curl -sf -o /dev/null -w "%{http_code}" "$URL/dashboard" | grep -q "200"; then
        log_ok "  /dashboard (SPA fallback) -> 200 OK"
    else
        log_fail "  /dashboard (SPA fallback) -> FALLO"
    fi
fi

echo ""
echo "=========================================="
echo -e "${GREEN}COMPLETADO${NC}"
echo "=========================================="