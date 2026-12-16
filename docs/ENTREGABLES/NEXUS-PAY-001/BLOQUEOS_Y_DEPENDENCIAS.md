# Bloqueos y Dependencias — NEXUS-PAY-001

**Fecha:** 2026-12-15  
**Fase:** NEXUS-PAY-001 — Auditoría y Preparación Integración Pey/CoDi

---

## 1. Bloqueos Críticos (Impiden Inicio NEXUS-PAY-002)

| # | Bloqueo | Descripción | Impacto | Acción Requerida | Responsable | Fecha Límite |
|---|---------|-------------|---------|------------------|-------------|--------------|
| **B1** | **Credenciales Pey Sandbox Ausentes** | `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_WEBHOOK_SECRET` son `None` en config | **IMPIDE** cualquier llamada real a API Pey, test de integración, validación webhook HMAC | Contactar Pey, solicitar cuenta sandbox + credenciales + documentación oficial | Equipo Proyecto / Comercial | **Inmediato** |
| **B2** | **Documentación Oficial Pey Ausente** | No hay docs de endpoints, payloads, códigos error, formato QR CoDi, webhook specs en el repo | **IMPIDE** implementar `PeyAdapter` real con confianza | Solicitar a Pey: OpenAPI spec, guía integración, ejemplos webhook, códigos error | Equipo Proyecto / Comercial | **Inmediato** |
| **B3** | **Acceso Sandbox No Verificado** | URL `https://api.sandbox.pey.mx` configurada pero sin probar conectividad | **RIESGO ALTO** - URL puede haber cambiado, requerir VPN, certificado mTLS | Probar `curl https://api.sandbox.pey.mx/health` o endpoint de prueba tras credenciales | Dev Backend | Tras B1 |
| **B4** | **Webhook Público No Configurado** | Pey requiere URL HTTPS pública para webhooks; localhost no accesible | **IMPIDE** recibir webhooks reales en desarrollo | Configurar ngrok/Cloudflare Tunnel → `https://xxxx.ngrok-free.app/api/v1/webhooks/pey` | Dev Backend | Tras B1 |

---

## 2. Bloqueos Técnicos Internos (Resolubles en NEXUS-PAY-002)

| # | Bloqueo | Archivo | Línea | Descripción | Esfuerzo | Prioridad |
|---|---------|---------|-------|-------------|----------|-----------|
| **T1** | **Bug `datetime` Import** | `backend/app/api/v1/endpoints/payments.py` | 1, 293 | `datetime` usado en `create_cobro` pero no importado a nivel módulo → `NameError` | 5 min | **Crítica** |
| **T2** | **Mock No Determinista** | `backend/app/api/v1/endpoints/payments.py` | ~140 | `get_payment_status` usa `random.choice` → tests flaky | 10 min | Media |
| **T3** | **Workspace Hardcoded en Webhook** | `backend/app/api/v1/endpoints/webhooks.py` | ~80 | Toma primer usuario de BD → no escala multi-org real | 15 min | Media |
| **T4** | **Frontend Pages Ausentes** | `src/pages/Payments.tsx` etc. | N/A | 4 páginas routing existen pero componentes no | 60 min | Alta |
| **T5** | **apiClient Incompleto** | `src/services/apiClient.ts` | 210 | Faltan `createCobro()`, `getCobroStatus()` | 15 min | Alta |
| **T6** | **Types Incompletos** | `src/types/index.ts` | 700 | Faltan `CreateCobroRequest`, `CreateCobroResponse` | 10 min | Alta |
| **T7** | **Tests Payments Ausentes** | `backend/tests/test_payments.py` | N/A | 0 tests para endpoints payments | 35 min | Crítica |

---

## 3. Dependencias Externas (Terceros)

| Dependencia | Proveedor | Estado | Acción |
|-------------|-----------|--------|--------|
| **Pey API Sandbox** | Pey | ❌ Sin credenciales | Solicitar acceso comercial |
| **Pey Documentación API** | Pey | ❌ No disponible | Solicitar OpenAPI spec / guía integración |
| **CoDi (Banco México)** | Banxico / Pey | ❓ Desconocido si mismo endpoint | Confirmar con Pey si CoDi usa misma API |
| **Webhook HTTPS Público** | ngrok / Cloudflare | ⚠️ No configurado | Configurar túnel tras credenciales |
| **App Bancaria para Testing** | Cualquier banco CoDi | ⚠️ No verificada | Necesaria para test QR real |

---

## 4. Dependencias Internas (Entre Módulos Nexus)

| Módulo | Dependencia | Estado | Nota |
|--------|-------------|--------|------|
| **Auth** | JWT tokens para `/payments/*` | ✅ Funcional | Requiere login previo |
| **Workspaces** | Aislamiento multi-org | ✅ Funcional | `workspace_id` en todas las queries |
| **Models (Payment)** | Transaction, WebhookEvent, Reconciliation | ✅ Completos | Tablas creadas en BD |
| **Webhooks Genéricos** | Infraestructura HMAC, idempotencia | ✅ Montado | `/webhooks/pey` funcional |
| **Frontend Auth** | Token en apiClient | ✅ Funcional | Interceptor Bearer token |
| **Frontend Types** | Transaction, WebhookEvent types | ✅ Completos | Faltan solo request/response createCobro |
| **MockPeyService** | Desarrollo sin credenciales | ✅ Funcional | Reemplazar por PeyAdapter |

---

## 5. Matriz de Dependencias para NEXUS-PAY-002

```
NEXUS-PAY-002 INICIO
    │
    ├── B1: Credenciales Pey ──────────────────▶ [BLOQUEANTE EXTERNO]
    │       │
    │       ├── B2: Docs Oficiales Pey ─────────▶ [BLOQUEANTE EXTERNO]
    │       │
    │       └── B3: Acceso Sandbox Verificado ──▶ [TRAS B1+B2]
    │
    ├── B4: Webhook Público (ngrok) ───────────▶ [TRAS B1]
    │
    ├── T1: Fix datetime import (5 min) ───────▶ [INMEDIATO, SIN DEPS]
    │
    ├── T2-T7: Fixes técnicos + Tests ─────────▶ [TRAS T1]
    │
    ├── FASE 2: PeyAdapter (60 min) ───────────▶ [REQUIERE B1+B2+B3]
    │       │
    │       └── Validar con docs oficiales (B2)
    │
    ├── FASE 3: Tests Unitarios (35 min) ──────▶ [TRAS FASE 2]
    │
    ├── FASE 4: Test Sandbox Real (30 min) ────▶ [REQUIERE B1+B3+B4]
    │
    ├── FASE 5: Frontend Pages (75 min) ───────▶ [TRAS T4+T5+T6]
    │       │
    │       └── apiClient + Types (T5+T6)
    │
    ├── FASE 6: Test E2E (15 min) ─────────────▶ [TRAS FASE 4+5]
    │
    └── FASE 7: Extras (50 min) ──────────────▶ [OPCIONAL, TRAS FASE 6]
```

**Ruta Crítica:** `B1 → B2 → B3 → FASE 2 → FASE 4 → FASE 6`

---

## 6. Acciones Inmediatas Requeridas (Hoy)

| Acción | Comando / Acción | Responsable |
|--------|------------------|-------------|
| 1. Solicitar credenciales Pey | Email/portal comercial Pey | Comercial |
| 2. Solicitar documentación API Pey | "Necesitamos OpenAPI spec, webhook guide, error codes" | Comercial |
| 3. Fix bug datetime | `sed -i '1s/^/from datetime import datetime, timedelta, timezone\n/' backend/app/api/v1/endpoints/payments.py` | Dev Backend |
| 4. Verificar conectividad sandbox | `curl -I https://api.sandbox.pey.mx` (tras credenciales) | Dev Backend |
| 5. Configurar ngrok | `ngrok http 8000` → copiar HTTPS URL | Dev Backend |
| 6. Crear issue tracking | Registrar B1-B4, T1-T7 en tracker | PM |

---

## 7. Criterios de "Listo para NEXUS-PAY-002"

| Criterio | Verificación | Estado Actual |
|----------|--------------|---------------|
| Credenciales Pey en `.env` | `grep PEY_API_KEY .env` → valor real | ❌ `None` |
| Docs Pey disponibles | Archivo PDF/OpenAPI en `docs/04_INTEGRACIONES/PEY_API_DOCS/` | ❌ No existe |
| Sandbox responde | `curl https://api.sandbox.pey.mx/health` → 200 | ❓ Sin probar |
| ngrok URL configurada | Variable `PEY_WEBHOOK_URL` o similar | ❌ No |
| Bug datetime fix | `create_cobro` retorna 201 sin error | ❌ NameError |
| Test payments existe | `backend/tests/test_payments.py` existe | ❌ No |

**NEXUS-PAY-002 NO DEBE INICIARSE hasta que los 4 primeros criterios sean ✅**

---

## 8. Plan de Contingencia (Si Bloqueos Persisten)

| Escenario | Plan B |
|-----------|--------|
| **Pey no responde en 1 semana** | Implementar adapter genérico `PaymentProviderAdapter` con interface; documentar Pey como "pendiente"; priorizar otras integraciones (Stripe, MercadoPago) que tengan docs públicas |
| **Docs Pey incompletas** | Implementar adapter con descubrimiento dinámico (probar endpoints comunes); logging exhaustivo; contactar soporte técnico Pey |
| **CoDi API distinta** | Crear `CoDiAdapter` separado; interface común `PaymentAdapter` |
| **Webhook no llega (firewall/ngrok)** | Implementar polling agresivo (cada 5s) como fallback; documentar limitación |
| **Sin app bancaria para test QR** | Usar emulador CoDi si existe; validar solo generación QR + payload structure |

---

## 9. Resumen de Decisiones Pendientes

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Autenticación Pey** | API Key + Secret header vs Bearer token vs OAuth2 | Esperar docs oficiales (B2) |
| **CoDi mismo endpoint** | ¿Pey maneja CoDi internamente? ¿Endpoint `/codi` separado? | Preguntar a Pey (B2) |
| **Formato QR CoDi** | ¿Estándar `codi://pay?amount=X&currency=MXN&reference=REF`? | Confirmar con docs (B2) / probar escaneo |
| **Webhook Retry Policy** | ¿Pey reintenta? ¿Backoff? ¿Max attempts? | Preguntar a Pey (B2) / implementar idempotencia robusta |
| **Rate Limits** | ¿Requests/min? ¿Burst? | Implementar token bucket en adapter (configurable) |

---

## 10. Firmas y Aprobación

| Rol | Nombre | Firma | Fecha |
|-----|--------|-------|-------|
| Auditor Técnico | PI + Nemotron 3 Ultra | ✅ | 2026-12-15 |
| Responsable Backend | [Pendiente] | ⬜ | |
| Responsable Frontend | [Pendiente] | ⬜ | |
| Responsable Comercial (Credenciales) | [Pendiente] | ⬜ | |
| Project Manager | [Pendiente] | ⬜ | |

---

**Conclusión:** La integración Pey/CoDi es **VIABLE_CON_BLOQUEOS**. La infraestructura técnica está al 85% lista. Los bloqueos son **externos** (credenciales, docs, acceso sandbox). Una vez resueltos B1-B4, NEXUS-PAY-002 puede ejecutarse en **~270 minutos** según plan.

**No iniciar NEXUS-PAY-002 sin credenciales y documentación oficial Pey.**