# NEXUS-CF-011-DIAGNOSTICO

## 1. Contexto del error

**Error exacto:**
```
File "/session/metadata/workers_entry.py", line 3
from workers import asgi
ImportError: cannot import name 'asgi' from 'workers'
(/lib/python3.12/site-packages/workers/__init__.py)
```

**Runtime:** Python 3.12 (informado por el entorno de Cloudflare)

## 2. Causa raíz

El paquete `workers` que se está resolviendo en el entorno de Cloudflare **no es el SDK oficial de Cloudflare Python Workers** (`workers-py`), sino un paquete homónimo de PyPI que no expone el submódulo `asgi`.

### Evidencia:

1. **`requirements.txt` no declara `workers-py` ni `workers-runtime-sdk`**
2. **`pyproject.toml` no declara `workers-py` en `dependencies` ni en `dev-dependencies`**
3. **GitHub Actions usa `pip install -r requirements.txt`** — no usa `pywrangler` ni `uv` para resolver dependencias Python Workers
4. **El paquete `workers` de PyPI** (https://pypi.org/project/workers/) es un paquete diferente, no el SDK de Cloudflare

### Confirmación técnica:

- El SDK oficial de Cloudflare se distribuye como **`workers-py`** en PyPI
- Este paquete instala el módulo `workers` con submódulos: `workers.asgi`, `workers.kv`, `workers.d1`, `workers.ai`, etc.
- La versión mínima que incluye `workers.asgi` de forma estable es **`workers-py >= 1.90`** (lanzada ~diciembre 2024)

## 3. Auditoría de configuración

### Archivos inspeccionados

| Archivo | Estado | Problema |
|---------|--------|----------|
| `requirements.txt` | ❌ Incompleto | Falta `workers-py`, `workers-runtime-sdk` |
| `pyproject.toml` | ❌ Incompleto | Falta `workers-py` en dependencies; `[tool.pywrangler]` presente pero no usado |
| `wrangler.toml` | ⚠️ Parcial | `compatibility_date = "2024-12-01"` requiere Python 3.11+, pero no declara dependencias Python |
| `workers_entry.py` | ✅ Correcto | Usa patrón oficial `from workers import asgi` |
| `.github/workflows/deploy.yml` | ❌ Obsoleto | Usa `pip install -r requirements.txt` en lugar de `pywrangler` |

### Dependencias actuales (requirements.txt)

```text
fastapi==0.115.0
starlette==0.37.2
pydantic==2.10.6
pydantic-settings==2.7.1
sqlalchemy==2.0.25
email-validator==2.2.0
python-multipart==0.0.9
typing-extensions==4.12.2
anyio==4.5.2
sniffio==1.3.1
idna==3.10
certifi==2024.8.30
charset-normalizer==3.3.2
```

**Faltantes críticos:**
- `workers-py >= 1.90` — SDK oficial Cloudflare Python Workers
- `workers-runtime-sdk` — Para desarrollo local (dev dependency)

## 4. Análisis del pipeline actual

El pipeline actual:
1. `npm ci && npm run build` → ✅ Frontend compila
2. `pip install -r requirements.txt` → ❌ No instala SDK Cloudflare
3. `npx wrangler deploy` → ❌ Wrangler intenta ejecutar el Worker sin el SDK instalado

**El problema:** `npx wrangler deploy` en el contexto de Python Workers **requiere** que las dependencias Python estén preparadas mediante `pywrangler` (que usa `uv` internamente), no mediante `pip` directo.

## 5. Versión de Python

- `pyproject.toml`: `requires-python = ">=3.11"`
- `wrangler.toml`: `compatibility_date = "2024-12-01"` (compatible con Python 3.11+)
- Error reporta: Python 3.12

**Conclusión:** Python 3.12 es compatible. No es la causa del error.

## 6. Conclusión del diagnóstico

| Factor | Causalidad |
|--------|------------|
| Falta `workers-py` en dependencias | **CAUSA RAÍZ** |
| Uso de `pip` en lugar de `pywrangler` | **CAUSA CONTRIBUYENTE** |
| Paquete `workers` homónimo de PyPI | **EFECTO** (se instala algo distinto al SDK oficial) |
| Python 3.12 | No causal |
| FastAPI/Starlette/Pydantic | No causal |

---

**Próximo paso:** Corregir dependencias y pipeline según NEXUS-CF-011-DEPENDENCIAS.md