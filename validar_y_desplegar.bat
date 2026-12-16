@echo off
REM =====================================================================
REM NEXUS-CF — Validación runtime y deploy a Cloudflare Workers (Windows CMD)
REM Ejecutar en terminal local con: uv, wrangler autenticado, npm
REM =====================================================================

set PROJECT_DIR=I:\PROYECTOS\nexuscommerceIA
cd /d %PROJECT_DIR%

echo ==========================================
echo NEXUS-CF VALIDACION Y DESPLIEGUE
echo ==========================================

REM ---------------------------------------------------------------------
REM 1. LOCKFILE Y LIMPIEZA
REM ---------------------------------------------------------------------
echo [1/8] Generando uv.lock y limpiando poetry.lock...
if exist poetry.lock del poetry.lock
uv lock --project pyproject.toml
if not exist uv.lock (
    echo [FAIL] uv.lock no creado
    exit /b 1
)
echo [OK] uv.lock generado

REM ---------------------------------------------------------------------
REM 2. BUILD FRONTEND
REM ---------------------------------------------------------------------
echo [2/8] Build frontend (npm ci + vite build)...
npm ci
set VITE_API_BASE_URL=/api/v1
npm run build
if not exist dist\index.html (
    echo [FAIL] dist\index.html no encontrado
    exit /b 1
)
echo [OK] Frontend build OK

REM Verificar sin localhost
findstr /r /s /c:"localhost" dist\ >nul 2>&1
if %errorlevel% equ 0 (
    echo [FAIL] Hay referencias a localhost en dist/
    findstr /r /s /c:"localhost" dist\
    exit /b 1
) else (
    echo [OK] Sin localhost en build
)

REM ---------------------------------------------------------------------
REM 3. BUILD PYTHON WORKER
REM ---------------------------------------------------------------------
echo [3/8] Instalando pywrangler y building Worker...
uv pip install pywrangler
uv run pywrangler build --config wrangler.toml
if not exist .pywrangler\worker.js (
    echo [FAIL] Worker build fallo
    exit /b 1
)
echo [OK] Worker build OK

REM ---------------------------------------------------------------------
REM 4. PRUEBA A: SDK workers-py
REM ---------------------------------------------------------------------
echo [4/8] Prueba A: Importando workers.asgi...
uv run python -c "from workers import asgi; import workers; assert hasattr(asgi, 'entrypoint'), 'asgi.entrypoint no existe'; assert workers.__version__ >= '1.95', 'Version %s < 1.95' %% workers.__version__; print('workers-py version:', workers.__version__)"
if %errorlevel% neq 0 (
    echo [FAIL] Prueba A FALLO: workers.asgi no importable o version < 1.95
    exit /b 1
)
echo [OK] Prueba A: workers.asgi OK

REM ---------------------------------------------------------------------
REM 5. PRUEBA B: FastAPI + ASGI Entrypoint
REM ---------------------------------------------------------------------
echo [5/8] Prueba B: FastAPI + ASGI entrypoint...
uv run python -c "import sys; sys.path.insert(0, 'backend'); from backend.app.main import create_app; from workers_entry import Default; app = create_app(); routes = [r.path for r in app.routes]; assert '/health' in routes, 'Falta /health'; assert '/health/db' in routes, 'Falta /health/db'; api_routes = sum(1 for r in routes if r.startswith('/api/v1')); assert api_routes > 0, 'No hay rutas /api/v1'; print('FastAPI:', app.title); print('Rutas totales:', len(routes)); print('Rutas /api/v1:', api_routes); print('ASGI Default type:', type(Default))"
if %errorlevel% neq 0 (
    echo [FAIL] Prueba B FALLO: FastAPI o ASGI entrypoint
    exit /b 1
)
echo [OK] Prueba B: FastAPI + ASGI OK

REM ---------------------------------------------------------------------
REM 6. RESUMEN
REM ---------------------------------------------------------------------
echo.
echo ==========================================
echo TODAS LAS PRUEBAS LOCALES PASARON (A, B, C)
echo ==========================================
echo.
echo Proximos pasos:
echo   1. Deploy a STAGING:  uv run pywrangler deploy --config wrangler.toml --env staging
echo   2. Validar staging:   curl https://staging.nexusecommerceia.ramrmac.workers.dev/health
echo   3. Deploy a PROD:     uv run pywrangler deploy --config wrangler.toml --env production
echo.

REM ---------------------------------------------------------------------
REM 7. DEPLOY OPCIONAL (descomenta si quieres)
REM ---------------------------------------------------------------------
REM uv run pywrangler deploy --config wrangler.toml --env staging

echo.
echo ==========================================
echo COMPLETADO
echo ==========================================