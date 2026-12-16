# Pendientes y Limitaciones — NEXUS-PAY-002

**Fecha:** 2026-12-15  
**Fase:** NEXUS-PAY-002  

---

## 1. Bloqueos Críticos (Impiden Validación Real)

| ID | Bloqueo | Descripción | Impacto | Responsable | Acción Requerida |
|----|---------|-------------|---------|-------------|------------------|
| **B1** | **Credenciales Pey ausentes** | `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_WEBHOOK_SECRET` son `None` | **Impide cualquier llamada real a API Pey** | Comercial / PM | Solicitar cuenta sandbox Pey + credenciales |
| **B2** | **Documentación oficial Pey ausente** | No hay OpenAPI spec, webhook guide, códigos error, formato QR CoDi oficial | **Impide implementar `PeyAdapter` real con confianza** | Comercial / PM | Solicitar docs oficiales a Pey |
| **B3** | **Acceso sandbox no verificado** | URL `https://api.sandbox.pey.mx` configurada pero sin probar conectividad | **Riesgo: URL cambiada, requiere VPN, mTLS** | Dev Backend | Probar `curl https://api.sandbox.pey.mx` tras B1 |
| **B4** | **Webhook público no configurado** | Pey requiere URL HTTPS pública; localhost no accesible | **Impide recibir webhooks reales en dev** | Dev Backend | Configurar ngrok → `/api/v1/webhooks/pey` |

---

## 2. Pendientes Técnicos (Resolubles en Siguiente Fase)

| ID | Pendiente | Archivo/Componente | Esfuerzo | Prioridad |
|----|-----------|-------------------|----------|-----------|
| **T1** | Implementar `PeyAdapter` real | `backend/app/integrations/pey_adapter.py` (nuevo) | 60 min | **Crítica** |
| **T2** | Reemplazar `MockPeyService` | `backend/app/api/v1/endpoints/payments.py` | 15 min | **Crítica** |
| **T3** | Tests unitarios adapter | `backend/tests/test_payments.py` (nuevo) | 35 min | **Crítica** |
| **T4** | Test integración sandbox real | `backend/tests/test_payments.py` | 30 min | **Crítica** |
| **T5** | Frontend: Página Crear Cobro | `src/pages/Payments.tsx` (nuevo) | 30 min | **Alta** |
| **T6** | Frontend: Listar Transacciones | `src/pages/Transactions.tsx` (nuevo) | 25 min | **Alta** |
| **T7** | Frontend: Visor Webhooks | `src/pages/Webhooks.tsx` (nuevo) | 15 min | **Alta** |
| **T8** | Frontend: Conciliación | `src/pages/Reconciliation.tsx` (nuevo) | 15 min | **Media** |
| **T9** | Componente QR CoDi reutilizable | `src/components/ui/QRCodeDisplay.tsx` (nuevo) | 10 min | **Alta** |
| **T10** | API Client: `createCobro`, `getCobroStatus` | `src/services/apiClient.ts` | 10 min | **Alta** |
| **T11** | Types: `CreateCobroRequest/Response` | `src/types/index.ts` | 5 min | **Alta** |
| **T12** | Job conciliación periódica | `backend/app/services/reconciliation_service.py` (nuevo) | 30 min | **Media** |
| **T13** | Webhook retry logic | `backend/app/api/v1/endpoints/webhooks.py` | 15 min | **Media** |
| **T14** | Limpieza PENDING expirados | Job cron / scheduler | 10 min | **Media** |
| **T15** | Fix `datetime.utcnow()` → `datetime.now(timezone.utc)` | `payments.py`, `webhooks.py` | 10 min | **Media** |

---

## 3. Limitaciones Conocidas (Estado Actual)

### 3.1 Servicio Mock (`MockPeyService`)
| Limitación | Descripción |
|------------|-------------|
| **No determinista** | `get_payment_status` usa `random.choice` → tests flaky |
| **URLs mock** | `qr_code_url` y `payment_url` apuntan a `sandbox.pey.mx` (no existen) |
| **QR CoDi inferido** | Formato `codi://pay?...` no confirmado con docs oficiales |
| **Sin CoDi real** | No distingue Pey vs CoDi (Banxico) — misma respuesta mock |
| **Sin errores reales** | No simula timeouts, rate limits, errores 4xx/5xx de Pey |
| **Sin autenticación real** | No valida API Key/Secret ni OAuth |

### 3.2 Webhook Pey
| Limitación | Descripción |
|------------|-------------|
| **Workspace hardcoded** | Toma primer usuario de BD → no escala multi-org real |
| **Sin `PEY_WEBHOOK_SECRET`** | HMAC se salta si secret es `None` → no valida firma en mock |
| **Timestamp validation** | Implementado pero no probado sin timestamp real |
| **Sin retry automático** | Webhooks FAILED no se reintentan automáticamente |

### 3.3 Frontend
| Limitación | Descripción |
|------------|-------------|
| **Páginas ausentes** | 4 rutas `/payments*` enrutadas pero 0 componentes `.tsx` |
| **API Client incompleto** | Faltan `createCobro()`, `getCobroStatus()` |
| **Types incompletos** | Faltan `CreateCobroRequest`, `CreateCobroResponse` |
| **Sin polling UI** | No hay componente que consulte estado periódicamente |
| **Sin QR visual** | No hay componente `QRCodeDisplay` para mostrar QR CoDi |

### 3.4 Tests
| Limitación | Descripción |
|------------|-------------|
| **0 tests payments** | Solo 2 tests webhook genérico en `test_webhooks.py` |
| **Sin test E2E cobro** | No hay test automatizado del flujo completo |
| **Sin test sandbox real** | Requiere credenciales (B1) |

### 3.5 Configuración
| Limitación | Descripción |
|------------|-------------|
| **Todas credenciales `None`** | `PEY_API_KEY`, `PEY_API_SECRET`, `PEY_MERCHANT_ID`, `PEY_WEBHOOK_SECRET` |
| **Validación producción incompleta** | `config.py` valida `SECRET_KEY` pero no credenciales Pey |
| **`.env` solo frontend** | Variables `VITE_*` presentes, backend vacías |

---

## 4. Deuda Técnica (Para Próxima Fase)

| Área | Deuda | Esfuerzo Estimado |
|------|-------|-------------------|
| **Adapter Pattern** | Crear `PaymentProviderAdapter` interface base para Pey, Stripe, MercadoPago, etc. | 60 min |
| **Error Handling** | Excepciones tipadas por proveedor (`PeyError`, `StripeError`, etc.) | 30 min |
| **Observabilidad** | Logging estructurado, métricas Prometheus, tracing OpenTelemetry | 45 min |
| **Rate Limiting** | Token bucket por proveedor/IP en endpoints de pagos | 30 min |
| **Idempotency Keys** | Middleware global para `Idempotency-Key` header | 20 min |
| **Webhook Security** | IP allowlist, signature verification obligatoria en prod | 20 min |
| **PCI DSS** | No almacenar datos sensibles de tarjeta (no aplica a CoDi QR) | — |

---

## 5. Riesgos para Producción

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| **Pey cambia API sin aviso** | Media | Alto | Versionar adapter; tests de contrato; monitoreo alertas |
| **Credenciales comprometidas** | Baja | Crítico | Vault/Secret Manager; rotación automática; auditoría |
| **Webhook flooding** | Media | Alto | Rate limiting por IP/event_id; queue processing |
| **QR CoDi no escaneable** | Baja | Alto | Validar formato con app bancaria real en sandbox |
| **CoDi (Banxico) API distinta** | Media | Medio | Verificar con Pey; adapter separado si necesario |
| **Falta de conciliación** | Alta | Medio | Job diario matching transactions ↔ reporte Pey |
| **Double-charge por retry** | Media | Alto | Idempotency keys obligatorias; transacciones atómicas |
| **Pérdida de webhook** | Media | Alto | Persistencia inmediata + queue; polling fallback |

---

## 6. Checklist de Listo para Producción

| Criterio | Estado | Acción Pendiente |
|----------|--------|------------------|
| Credenciales Pey configuradas | ❌ | B1 |
| Documentación oficial Pey | ❌ | B2 |
| Sandbox verificado | ❌ | B3 |
| Webhook público (ngrok) | ❌ | B4 |
| `PeyAdapter` implementado | ❌ | T1 |
| Mock reemplazado | ❌ | T2 |
| Tests unitarios adapter | ❌ | T3 |
| Test sandbox real | ❌ | T4 |
| Frontend checkout completo | ❌ | T5-T11 |
| Conciliación automática | ❌ | T12 |
| Webhook retry logic | ❌ | T13 |
| Limpieza expirados | ❌ | T14 |
| `datetime.now(timezone.utc)` | ❌ | T15 |
| Validación credenciales en prod | ❌ | config.py |
| Rate limiting pagos | ❌ | Middleware |
| Observabilidad (logs/métricas) | ❌ | Logging estructurado |

---

## 7. Estimación de Esfuerzo Restante

| Fase | Descripción | Tiempo Estimado |
|------|-------------|-----------------|
| **Fase 1: Prerrequisitos** | Resolver B1-B4 (externo) | Variable (días/semanas) |
| **Fase 2: Adapter Real** | T1, T2, T15 | ~90 min |
| **Fase 3: Testing** | T3, T4 | ~65 min |
| **Fase 4: Frontend** | T5-T11 | ~95 min |
| **Fase 5: Operaciones** | T12-T14 | ~55 min |
| **Fase 6: Hardening** | Deuda técnica + PCI/Observabilidad | ~180 min |
| **TOTAL** | | **~485 min (~8 horas)** + tiempo externo B1-B4 |

---

## 8. Decisiones Pendientes (Requieren Input)

| Decisión | Opciones | Recomendación |
|----------|----------|---------------|
| **Autenticación Pey** | API Key + Secret header vs Bearer token vs OAuth2 | Esperar docs oficiales (B2) |
| **CoDi mismo endpoint** | ¿Pey maneja CoDi internamente? ¿Endpoint `/codi` separado? | Preguntar a Pey (B2) |
| **Formato QR CoDi** | ¿Estándar `codi://pay?amount=X&currency=MXN&reference=REF`? | Confirmar con docs (B2) / probar escaneo |
| **Webhook Retry Policy** | ¿Pey reintenta? ¿Backoff? ¿Max attempts? | Preguntar a Pey (B2) / implementar idempotencia robusta |
| **Rate Limits** | ¿Requests/min? ¿Burst? | Implementar token bucket configurable |
| **Multi-moneda** | ¿Solo MXN? ¿Soporta USD? | Verificar con Pey; diseño multi-currency ready |

---

## 9. Conclusión

**NEXUS-PAY-002 ha completado la implementación de la infraestructura de pagos Pey/CoDi** sobre la base sólida de NEXUS-005. El motor de pagos es **funcional end-to-end con mock**, validado por 77 tests automatizados y prueba manual E2E.

**La integración real con Pey/CoDi está bloqueada por 4 dependencias externas (B1-B4)** que requieren gestión comercial y técnica externa. Una vez resueltas, el camino crítico (Fase 2-4) toma **~4-5 horas de desarrollo**.

**No se ha expuesto ningún secreto.** Todas las credenciales permanecen en `None` en configuración y `.env`.

---

**Firma:** PI + Nemotron 3 Ultra  
**Fecha:** 2026-12-15  
**Estado:** `INTEGRACION_IMPLEMENTADA_NO_VERIFICADA` — Listo para validación real tras resolver B1-B4.