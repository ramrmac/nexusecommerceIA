# Estado de Integraciones IA — NEXUS-004

**Fecha:** 2026-12-15  
**Fase:** NEXUS-004  
**Estado:** PARCIAL

## 1. Propósito

Resumen del estado real de todas las integraciones (proveedores afiliados, WhatsApp, Pey/CoDi, webhooks, IA/Ollama) dentro de NEXUS-004.

## 2. Tabla de estado por área

| Área | Clasificación | Evidencia | Comentario |
|------|--------------|-----------|------------|
| Redes de afiliados | SOLO_DOCUMENTADA | `MATRIZ_PROVEEDORES.md` (todas `INVESTIGADA`); `config.py` placeholders vacíos | Sin adaptadores ni credenciales |
| WhatsApp | NO_IMPLEMENTADA | `config.py` placeholders vacíos; no hay adaptador ni webhook | Sin cuenta Meta Business |
| Pey / CoDi | NO_IMPLEMENTADA | `config.py` placeholders vacíos; `payment.py` modelo sin servicio | Sin credenciales ni sandbox |
| Webhooks | IMPLEMENTADA_NO_VERIFICADA | `webhooks.py` existe pero no montado (404) | Sin secretos ni eventos reales |
| Agentes IA | IMPLEMENTADA_NO_VERIFICADA | `agents.py` CRUD existe pero no montado (404) | Sin ejecución ni Ollama |
| Delegación Ollama | NO_IMPLEMENTADA | `config.py` solo URLs; `TODO` en `health.py` | Sin cliente HTTP ni delegación |
| Memoria CVA | NO_IMPLEMENTADA | `CVA_VAULT_PATH = None` | Sin implementación |
| Workflows | IMPLEMENTADA_NO_VERIFICADA | `workflows.py` existe pero no montado (404) | Sin motor de ejecución |
| Seguridad | PARCIAL | JWT + API Key scheme en OpenAPI; CORS; auth no montado | Sin secretos reales |
| Frontend | SIMULADA | `mockData.ts`; páginas no consumen backend real | Datos simulados |

## 3. Qué está verificado como funcionando

- Arranque del backend FastAPI (`uvicorn app.main:app`).
- Base de datos sqlite (`nexus.db`) conectada (`init_db`, `/health/db`).
- Endpoint `/api/v1/products` montado y respondiendo con datos simulados.
- Endpoint `/api/v1/health/db` respondiendo `database: connected`.
- Build del frontend (`vite build`) generando `dist/`.

## 4. Qué NO funciona / no está implementado

- Endpoints de agentes, webhooks, workflows, pagos, conversaciones, usuarios, analítica, market, workspaces: definidos pero **no montados** (404).
- Delegación a Ollama: no hay código de llamada al modelo.
- Integraciones externas (WhatsApp, Pey, CoDi, afiliados): sin adaptadores ni credenciales.
- Pruebas automatizadas: no existen archivos de prueba (`backend/tests/` vacío).

## 5. Archivos relevantes

- `backend/app/api/v1/router.py`
- `backend/app/core/config.py`
- `backend/app/main.py`
- `docs/04_INTEGRACIONES/MATRIZ_PROVEEDORES.md`

---
**Estado NEXUS-004:** PARCIAL — base técnica verificada; integraciones críticas no implementadas.
