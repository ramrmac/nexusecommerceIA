# NEXUS-CF-013-BUNDLE

## Reducción del bundle de producción

El último despliegue intentaba adjuntar 108 módulos, incluyendo archivos de prueba, scripts de depuración y artefactos innecesarios.

## Mecanismo de exclusión: `.wranglerignore`

Se creó el archivo `.wranglerignore` en la raíz del proyecto con las siguientes exclusiones:

```
backend/tests/
backend/test_debug2.py
backend/test_debug3.py
backend/test_offers_debug.py
test_conv.py
test_debug.py
test_offers_debug.py
fix_charts.py
fix_charts_ts.py
fix_css_final.py
fix_formatter.py
fix_mockdata.py
test_output.txt
test_conv_output.txt
tsc_output.txt
tsc_output2.txt
node_modules/
scripts/*.py
scripts/*.sql
__pycache__/
.pywrangler/
.pytest_cache/
*.md
docs/
.git/
.github/
docker-compose*.yml
Dockerfile*
Caddyfile
nginx.frontend.conf
kill_ports.ps1
index.html
postcss.config.js
tailwind.config.js
tsconfig*.json
.poetry/
.poetry.lock
```

## Archivos CONSERVADOS en el bundle (necesarios para runtime)

| Categoría | Archivos |
|-----------|----------|
| Entry point | `workers_entry.py` |
| Backend principal | `backend/app/**/*.py` (todos los módulos de aplicación) |
| Configuración | `wrangler.toml`, `pyproject.toml`, `requirements.txt` |
| Frontend | `dist/**` (build de React/Vite) |
| Dependencias Python | Resueltas por `uv` + `pywrangler` |
| Migraciones SQL | `scripts/d1_schema.sql` (referencia, no se ejecuta automáticamente) |

## Archivos EXCLUIDOS del bundle

| Categoría | Archivos excluidos |
|-----------|-------------------|
| Pruebas | `backend/tests/`, `test_*.py`, `backend/test_*.py` |
| Depuración | `fix_*.py`, `test_output*.txt`, `tsc_output*.txt` |
| Herramientas de desarrollo | `node_modules/`, `scripts/*.py`, `scripts/*.sql` |
| Artefactos | `__pycache__/`, `.pywrangler/`, `.pytest_cache/` |
| Documentación | `*.md`, `docs/` |
| Configuración de repo | `.git/`, `.github/`, `docker-compose*.yml`, `Dockerfile*` |
| Configuración local | `postcss.config.js`, `tailwind.config.js`, `tsconfig*.json` |

## Verificación de reducción

Antes de la corrección: ~108 módulos incluidos (incluyendo pruebas y scripts de debug).

Después de la corrección: Solo los módulos esenciales de la aplicación backend + frontend estático en `dist/`.

## Nota

Los archivos excluidos del bundle se conservan en el repositorio pero no se empaquetan en el Worker de producción.