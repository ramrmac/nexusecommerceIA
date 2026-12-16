# NEXUS-CF-013-DIAGNOSTICO

## 1. Contexto y error

**Error exacto:**
```
File "/session/metadata/workers_entry.py", line 3
from workers import asgi
ImportError: cannot import name 'asgi' from 'workers'
(/lib/python3.12/site-packages/workers/__init__.py)
```
**Runtime:** Python 3.12
**Wrangler:** 4.175.0
**Comando que falla:** `npx wrangler deploy`
**Error code:** 10021

El frontend compila correctamente (`npm ci && npm run build` → `dist/` generado).

## 2. Causa raíz

El paquete `workers` resolviendo en el entorno de Cloudflare **NO es el SDK oficial `workers-py`**, sino un paquete homónimo de PyPI que no expone el submódulo `asgi`.

**Evidencia:**
- `pyproject.toml` no declaraba `workers-py` ni `workers-runtime-sdk` como dependencias
- `requirements.txt` no las incluía
- El pipeline usaba `npx wrangler deploy` directo sin `pywrangler` (no prepara dependencias Python Workers)
- El paquete `workers` de PyPI es distinto al SDK oficial `workers-py` de Cloudflare

## 3. Archivos inspeccionados

| Archivo | Estado | Hallazgo |
|---------|--------|----------|
| `pyproject.toml` | Sin `workers-py` | Falta SDK oficial Cloudflare |
| `requirements.txt` | Sin `workers-py` | Falta SDK oficial Cloudflare |
| `wrangler.toml` | `[assets.ignore]` inválido | Campo no soportado por Wrangler |
| `workers_entry.py` | `from workers import asgi` | Correcto, pero SDK no disponible |
| `backend/app/main.py` | `create_app()` con bindings | Correcto |
| `.github/workflows/deploy.yml` | `npx wrangler deploy` directo | Omite preparación de Python |
| `.wranglerignore` | No existía | Ahora creado para excluir pruebas/debug |

## 4. Determinaciones

| Pregunta | Respuesta |
|----------|-----------|
| ¿Qué paquete `workers` está instalado? | Homónimo de PyPI (no oficial) |
| ¿Hay conflicto con SDK oficial? | Sí, se instala el equivocado |
| ¿Versión de `workers-py`? | No declarada (no instalada) |
| ¿Versión de `workers-runtime-sdk`? | No declarada (no instalada) |
| ¿`workers.asgi` disponible? | No, en el paquete homónimo |
| ¿Wrangler omite Pywrangler? | Sí, usaba `npx wrangler deploy` directo |
| ¿Discrepancia Python 3.12? | No es causal; Python 3.11+ es compatible |
| ¿Bundle incompleto? | Sí, falta SDK oficial |

## 5. Conclusión

La causa raíz es la ausencia de `workers-py>=1.95` en las dependencias y el uso de `npx wrangler deploy` sin `pywrangler`, lo que provoca que se instale el paquete `workers` incorrecto y el Worker no pueda inicializarse.