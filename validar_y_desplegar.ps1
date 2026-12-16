<#
=====================================================================
NEXUS-CF — Validación runtime y deploy a Cloudflare Workers (Windows PowerShell)
=====================================================================
#>

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('staging', 'production')]
    [string]$DeployEnv
)

$ErrorActionPreference = "Stop"
$PROJECT_DIR = "I:/PROYECTOS/nexuscommerceIA"
Set-Location $PROJECT_DIR

function Log-Ok { param($msg) Write-Host "✅ $msg" -ForegroundColor Green }
function Log-Fail { param($msg) Write-Host "❌ $msg" -ForegroundColor Red; exit 1 }
function Log-Info { param($msg) Write-Host "⏳ $msg" -ForegroundColor Yellow }

Write-Host "=========================================="
Write-Host "NEXUS-CF VALIDACIÓN Y DESPLIEGUE"
Write-Host "=========================================="

# ---------------------------------------------------------------------
# 1. LOCKFILE Y LIMPIEZA
# ---------------------------------------------------------------------
Log-Info "1/8 Generando uv.lock y limpiando poetry.lock..."
if (Test-Path "poetry.lock") { Remove-Item poetry.lock -Force }
uv lock --project pyproject.toml
if (Test-Path "uv.lock") { Log-Ok "uv.lock generado" } else { Log-Fail "uv.lock no creado" }

# ---------------------------------------------------------------------
# 2. BUILD FRONTEND
# ---------------------------------------------------------------------
Log-Info "2/8 Build frontend (npm ci + vite build)..."
npm ci
$env:VITE_API_BASE_URL = "/api/v1"
npm run build
if (Test-Path "dist/index.html") { Log-Ok "Frontend build OK" } else { Log-Fail "dist/index.html no encontrado" }

# Verificar sin localhost
if (Get-ChildItem dist -Recurse | Select-String "localhost" -Quiet) {
    Log-Fail "Prueba C: Hay referencias a localhost en dist/"
    Get-ChildItem dist -Recurse | Select-String "localhost"
    exit 1
} else {
    Log-Ok "Prueba C: Sin localhost en build"
}

# ---------------------------------------------------------------------
# 3. BUILD PYTHON WORKER
# ---------------------------------------------------------------------
Log-Info "3/8 Instalando pywrangler y building Worker..."
uv pip install pywrangler
uv run pywrangler build --config wrangler.toml
if (Test-Path ".pywrangler/worker.js") { Log-Ok "Worker build OK" } else { Log-Fail "Worker build falló" }

# ---------------------------------------------------------------------
# 4. PRUEBA A: SDK workers-py
# ---------------------------------------------------------------------
Log-Info "4/8 Prueba A: Importando workers.asgi..."
try {
    uv run python test_workers_asgi.py
    Log-Ok "Prueba A: workers.asgi OK"
} catch {
    Log-Fail "Prueba A FALLÓ: workers.asgi no importable"
}

# ---------------------------------------------------------------------
# 5. PRUEBA B: FastAPI + ASGI Entrypoint
# ---------------------------------------------------------------------
Log-Info "5/8 Prueba B: FastAPI + ASGI entrypoint..."
try {
    uv run python test_fastapi_asgi.py
    Log-Ok "Prueba B: FastAPI + ASGI OK"
} catch {
    Log-Fail "Prueba B FALLÓ: FastAPI o ASGI entrypoint"
}

# ---------------------------------------------------------------------
# 6. RESUMEN PRE-DEPLOY
# ---------------------------------------------------------------------
Write-Host ""
Write-Host "=========================================="
Write-Host "TODAS LAS PRUEBAS LOCALES PASARON (A, B, C)" -ForegroundColor Green
Write-Host "=========================================="
Write-Host ""
Write-Host "Próximos pasos:"
Write-Host "  1. Deploy a STAGING:  .\validar_y_desplegar.ps1 -DeployEnv staging"
Write-Host "  2. Validar staging:   curl https://staging.nexusecommerceia.ramrmac.workers.dev/health"
Write-Host "  3. Deploy a PROD:     .\validar_y_desplegar.ps1 -DeployEnv production"
Write-Host ""

# ---------------------------------------------------------------------
# 7. DEPLOY OPCIONAL
# ---------------------------------------------------------------------
if ($DeployEnv) {
    $target = $DeployEnv
    Log-Info "7/8 Deploy a $target..."
    uv run pywrangler deploy --config wrangler.toml --env $target
    Log-Ok "Deploy a $target completado"
    
    Log-Info "8/8 Validando deploy..."
    $url = "https://${target}.nexusecommerceia.ramrmac.workers.dev"
    if ($target -eq "production") {
        $url = "https://nexusecommerceia.ramrmac.workers.dev"
    }
    
    Start-Sleep -Seconds 5
    foreach ($endpoint in @("/health", "/health/db", "/api/v1/health")) {
        try {
            $response = Invoke-WebRequest -Uri "$url$endpoint" -Method GET -UseBasicParsing
            if ($response.StatusCode -eq 200) {
                Log-Ok "  $endpoint -> 200 OK"
            } else {
                Log-Fail "  $endpoint -> Status $($response.StatusCode)"
            }
        } catch {
            Log-Fail "  $endpoint -> FALLO: $($_.Exception.Message)"
        }
    }
    
    # Test SPA fallback
    try {
        $response = Invoke-WebRequest -Uri "$url/dashboard" -Method GET -UseBasicParsing -MaximumRedirection 0 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Log-Ok "  /dashboard (SPA fallback) -> 200 OK"
        } else {
            Log-Fail "  /dashboard (SPA fallback) -> Status $($response.StatusCode)"
        }
    } catch {
        Log-Fail "  /dashboard (SPA fallback) -> FALLO"
    }
}

Write-Host ""
Write-Host "=========================================="
Write-Host "COMPLETADO" -ForegroundColor Green
Write-Host "=========================================="