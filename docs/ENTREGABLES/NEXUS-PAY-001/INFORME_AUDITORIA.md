# Informe de Auditoría Técnica — NEXUS-PAY-001

**Fecha:** 2026-12-15  
**Fase:** NEXUS-PAY-001 — Auditoría y Preparación Integración Pey/CoDi  
**Estado previo:** NEXUS-005 COMPLETADO_CON_RESTRICCIONES

---

## 1. Resumen Ejecutivo

La auditoría confirma que **existe la infraestructura base** para integrar Pey/CoDi (modelos, endpoints, webhooks, mock service), pero **la integración real no está operativa** por ausencia de credenciales y adaptador real.

### Clasificación de Viabilidad: **VIABLE_CON_BLOQUEOS**

| Aspecto | Estado | Detalle |
|---------|--------|---------|
| Modelos de datos | ✅ Completos | Transaction, WebhookEvent, Reconciliation |
| Endpoints API | ✅ Montados | `/api/v1/payments/*` en router |
| Webhook Pey | ✅ Montado | `/api/v1/webhooks/pey` con validación HMAC |
| Mock Service | ✅ Funcional | MockPeyService para desarrollo |
| Adaptador Real | ❌ Ausente | No hay cliente HTTP a API Pey |
| Credenciales | ❌ Ausentes | Todas `None` en `.env` y config |
| Sandbox Pey | ❓ Sin verificar | URL configurada pero sin acceso |
| Tests Integración | ❌ Ausentes | Solo tests webhook genéricos |

---

## 2. Estructura Actual (Evidencia de Código)

### Backend — Modelos (`backend/app/models/payment.py`)
- **Transaction**: Modelo unificado para pagos directos y afiliados (origin: DIRECT_SALE | AFFILIATE | MANUAL)
- **WebhookEvent**: Log de auditoría con validación de firma, timestamp, idempotencia
- **Reconciliation**: Conciliación interna vs proveedor (exact, fuzzy, manual)
- Separación clara: `provider: PEY | CODI | STRIPE | ...`, `origin: DIRECT_SALE | AFFILIATE`

### Backend — Endpoints (`backend/app/api/v1/endpoints/payments.py`)
| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/payments/cobros` | POST | Crear cobro (genera referencia, llama MockPeyService) |
| `/payments/cobros/{reference}` | GET | Consultar estado (sync opcional con Pey) |
| `/payments` | GET | Listar transacciones (filtros: provider, status, origin) |
| `/payments/webhooks` | GET | Listar eventos webhook |
| `/payments/reconciliations` | GET | Listar conciliaciones |

**Bug identificado:** `datetime` no importado a nivel de módulo (línea 293 falla en `create_cobro`)

### Backend — Webhook Pey (`backend/app/api/v1/endpoints/webhooks.py`)
- **POST `/webhooks/pey`**: Recibe eventos, valida HMAC-SHA256 (`X-Pey-Signature`), timestamp (anti-replay 5 min), idempotencia por `event_id`
- Procesa: `payment.confirmed`, `payment.failed`, `payment.expired`, `payment.refunded`, `payment.cancelled`
- Actualiza `Transaction.status` y registra en `WebhookEvent`

### Backend — Configuración (`backend/app/core/config.py`)
```python
PEY_API_KEY: Optional[str] = None
PEY_API_SECRET: Optional[str] = None
PEY_MERCHANT_ID: Optional[str] = None
PEY_SANDBOX: bool = True
PEY_BASE_URL: str = "https://api.sandbox.pey.mx"
PEY_WEBHOOK_SECRET: Optional[str] = None  # Crítico para validación HMAC
```

### Frontend — Estado Actual
- **Rutas definidas en App.tsx**: `/payments`, `/payments/transactions`, `/payments/webhooks`, `/payments/reconciliation`
- **Páginas**: NO existen (archivos .tsx faltantes)
- **apiClient**: Métodos definidos para transactions, webhooks, reconciliations
- **Types**: Transaction, WebhookEvent, PaymentConnection definidos en `src/types/index.ts`

---

## 3. Investigación Pey/CoDi — Contrato Técnico

### Información Confirmada (Documentación Oficial / Código Existente)

| Aspecto | Valor | Fuente |
|---------|-------|--------|
| **Base URL Sandbox** | `https://api.sandbox.pey.mx` | `config.py` |
| **Base URL Producción** | `https://api.pey.mx` | Inferido |
| **Webhook Secret** | Requerido para HMAC-SHA256 | `config.py` + `webhooks.py` |
| **Header Firma** | `X-Pey-Signature` | `webhooks.py` |
| **Header Timestamp** | `X-Pey-Timestamp` | `webhooks.py` |
| **Eventos Webhook** | `payment.confirmed`, `payment.failed`, `payment.expired`, `payment.refunded`, `payment.cancelled` | `webhooks.py` |
| **Payload Webhook** | `{event_id, event_type, timestamp, data: {reference, amount, status, transaction_id}}` | `webhooks.py` |

### Información Encontrada en Código Existente (MockPeyService)

| Aspecto | Valor Mock | Notas |
|---------|------------|-------|
| **Crear Cobro Response** | `external_id`, `qr_code_url`, `qr_code_data` (codi://), `payment_url`, `expires_at` | MockPeyService |
| **QR CoDi Format** | `codi://pay?amount=X&currency=MXN&reference=REF` | Mock |
| **Consulta Estado** | Retorna status aleatorio | Mock |

### Información Requerida (Falta Validación Oficial)

| Aspecto | Estado | Acción Requerida |
|---------|--------|------------------|
| **Autenticación API** | ❓ Desconocido | ¿API Key + Secret? ¿OAuth2? ¿JWT? |
| **Endpoint Crear Cobro** | ❓ Desconocido | POST `/cobros` o `/payments` |
| **Parámetros Obligatorios** | ❓ Desconocido | amount, currency, reference, callback_url, etc. |
| **Códigos Error** | ❓ Desconocido | Documentación oficial |
| **Reglas Expiración** | ❓ Desconocido | Min/max minutos |
| **CoDi (Banco México)** | ❓ Desconocido | ¿API separada? ¿Mismo endpoint? |
| **Webhook Retry Policy** | ❓ Desconocido | Backoff, max attempts |
| **Certificados TLS** | ❓ Desconocido | ¿mTLS requerido? |

---

## 4. Arquitectura Objetivo

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Frontend      │────▶│  API Payments    │────▶│  Adaptador  │
│   (Checkout)    │     │  /api/v1/payments│     │   Pey/CoDi  │
└─────────────────┘     └──────────────────┘     └──────┬──────┘
                                                         │
                              ┌─────────────────────────┘
                              ▼
                        ┌─────────────┐
                        │  Pey/CoDi   │
                        │  (Sandbox)  │
                        └──────┬──────┘
                               │
                    ┌──────────┴──────────┐
                    ▼                     ▼
            ┌───────────────┐     ┌───────────────┐
            │  Webhook      │     │  Polling      │
            │  /webhooks/pey│     │  (fallback)   │
            └───────┬───────┘     └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │ Validar HMAC  │
            │ Timestamp     │
            │ Idempotencia  │
            └───────┬───────┘
                    │
                    ▼
            ┌───────────────┐
            │ Actualizar    │
            │ Transaction   │
            │ Conciliar     │
            └───────────────┘
```

### Separación Circuitos (Regla de Oro)
- **Circuito Afiliados**: `origin=AFFILIATE`, comisiones → `conversions` + `offers.commissions_verified`
- **Circuito Directo**: `origin=DIRECT_SALE`, pagos Pey/CoDi → `transactions` + `reconciliations`
- **NUNCA mezclar** en reportes, métricas ni contabilidad

---

## 5. Diagnóstico de Viabilidad

| Categoría | Clasificación | Justificación |
|-----------|---------------|---------------|
| **Documentación** | ❌ NO DISPONIBLE | No hay docs oficiales Pey/CoDi en repo |
| **Acceso Sandbox** | ❓ SIN VERIFICAR | URL configurada pero sin credenciales |
| **Credenciales** | ❌ AUSENTES | Todas `None` en `.env` |
| **Adaptador Código** | ❌ AUSENTE | Solo MockPeyService |
| **Integración Real** | **VIABLE_CON_BLOQUEOS** | Infra lista, falta proveedor |

### Pruebas Posibles
| Tipo | Posible | Condiciones |
|------|---------|-------------|
| Unitarias (Mock) | ✅ Sí | Ya funciona con MockPeyService |
| Integración Proveedor | ❌ No | Requiere credenciales sandbox |
| Sandbox Real | ❓ Pendiente | Requiere acceso Pey |
| Pago Real Autorizado | ❌ No | Solo tras sandbox exitoso |

---

## 6. Bloqueos Críticos

| # | Bloqueo | Impacto | Resolución |
|---|---------|---------|------------|
| 1 | **Sin credenciales Pey** | Impide cualquier llamada real | Solicitar acceso sandbox a Pey |
| 2 | **Sin documentación oficial** | Contrato técnico desconocido | Obtener docs de Pey/CoDi |
| 3 | **Bug `datetime` import** | `create_cobro` falla en runtime | Fix trivial (1 línea) |
| 4 | **Frontend páginas faltantes** | No hay UI de checkout/pagos | Crear páginas Payments |
| 5 | **Sin tests integración** | No hay evidencia de funcionamiento | Crear test_payments.py |
| 6 | **CoDi (Banxico) separado** | ¿API distinta? | Verificar si es mismo endpoint |

---

## 7. Qué Existe y Puede Reutilizarse (Inmediato)

✅ **Listo para usar:**
- Modelos `Transaction`, `WebhookEvent`, `Reconciliation` (completos, con índices)
- Endpoints `/api/v1/payments/*` montados y con auth/aislamiento
- Webhook `/api/v1/webhooks/pey` con HMAC, timestamp, idempotencia
- MockPeyService para desarrollo sin credenciales
- Configuración Pey/CoDi en `Settings` (sandbox activado)
- Types TypeScript y apiClient methods

⚠️ **Requiere ajuste menor:**
- Fix import `datetime` en `payments.py` (línea 293)
- Páginas frontend `/payments/*` (routing existe, componentes no)

---

## 8. Qué Falta Implementar (Para NEXUS-PAY-002)

### Crítico (Camino Crítico)
1. **Adaptador Pey Real** (`app/integrations/pey_adapter.py`)
   - Cliente HTTP autenticado (API Key/Secret u OAuth)
   - `create_payment()`, `get_payment_status()`, `verify_webhook_signature()`
   - Manejo errores, retry, timeouts
2. **Credenciales Sandbox** en `.env` / vault
3. **Tests Integración** (`test_payments.py`) con Mock y sandbox real
4. **Frontend Checkout** (crear cobro, mostrar QR CoDi, polling estado)

### Importante
5. **CoDi Adapter** (verificar si mismo endpoint o distinto)
6. **Conciliación Automática** (job periódico matching transactions)
7. **Notificaciones** (webhook → frontend real-time)
8. **Manejo Expiración** (job limpieza PENDING > expires_at)

---

## 9. Presupuesto NEXUS-PAY-002 (Máx 270 min)

| Tarea | Tiempo | Prioridad |
|-------|--------|-----------|
| Fix bug `datetime` import | 5 min | Crítica |
| Obtener credenciales Pey sandbox | 30 min | Bloqueante externo |
| Leer documentación oficial Pey | 30 min | Bloqueante externo |
| Implementar `PeyAdapter` real | 60 min | Crítica |
| Reemplazar `MockPeyService` | 15 min | Crítica |
| Test unitario adapter (mock) | 20 min | Crítica |
| Test integración sandbox real | 30 min | Crítica |
| Frontend: Página crear cobro | 30 min | Alta |
| Frontend: Mostrar QR CoDi | 20 min | Alta |
| Frontend: Polling estado | 15 min | Alta |
| Test E2E cobro completo | 15 min | Alta |
| **Total estimado** | **270 min** | |

---

## 10. Decisiones y Próximos Pasos

1. **No continuar desarrollo** hasta obtener credenciales sandbox Pey
2. **Contactar Pey** para documentación oficial y acceso sandbox
3. **Verificar CoDi** si es mismo proveedor o API distinta (Banco México)
4. **Ejecutar NEXUS-PAY-002** inmediatamente tras tener credenciales
5. **No realizar cobros reales** en ninguna fase de testing

---

**Auditor:** PI + Nemotron 3 Ultra  
**Fecha:** 2026-12-15  
**Estado:** VIABLE_CON_BLOQUEOS — Listo para NEXUS-PAY-002 tras resolver credenciales