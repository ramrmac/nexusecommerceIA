# AUDITORIA INICIAL — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005 — Integración Pey, cierre transaccional y validación E2E  
**Fecha:** 2026-12-17  
**Estado:** Auditoría completada, estado validado contra backend activo  

---

## 1. Estado real del repositorio (validado en vivo)

### Backend (puerto 8000 verificado)
- FastAPI operativo: `GET /health` → `200 OK`, `GET /health/db` → `200 OK`
- Autenticación JWT: `POST /api/v1/auth/register` + `POST /api/v1/auth/login` → `200 OK` con token Bearer
- Endpoints de pago:
  - `POST /api/v1/payments/cobros` → `201 Created` — crea transacción con `is_simulated=True`
  - `GET /api/v1/payments/cobros/{reference}` — consulta transacción
  - `GET /api/v1/payments/transactions` — listado paginado con filtros
  - `GET /api/v1/payments/webhooks` → `[]` (vacío)
  - `GET /api/v1/payments/reconciliations` → `[]` (vacío)
- MockPeyService: `get_payment_status()` devuelve `"pending"` estable (no aleatorio)
- `is_simulated=True` persistido en transacciones creadas vía mock
- `is_simulated` incluido en `PaymentRequestResponse` y `TransactionResponse`

### Frontend (compila y pasa TypeScript)
- `src/pages/Payments.tsx` — página funcional con listado, formulario, vista detalle
- `src/types/index.ts` — `TransactionStatus` incluye `'confirmed'`; añadido `isSimulated`
- `src/services/apiClient.ts` — `payments.createCobro()`, `payments.getCobro()`, `payments.getTransactions()`, `payments.getReconciliations()`
- Build: `npm run build` exitoso (0 errores TS)
- Linter: `npx oxlint` sin errores bloqueantes

### Dependencias externas pendientes
- **Pey real:** `PEY_API_KEY` no configurada en `backend/` (devuelve `None` al cargar config)
- **Webhooks:** No existe endpoint receptor `POST /webhooks/pey`
- **Build frontal con navegador:** No se ejecutó `npm run dev` en entorno de navegador
- **E2E completa:** No se ejecutó recorrido E2E con navegador real

---

## 2. Modelo Transaction (validado en vivo)

Tabla `transactions` en SQLite con las columnas verificadas:
- `reference` (VARCHAR 100, único, indexado)
- `external_id` (VARCHAR 255, indexado)
- `amount` (FLOAT)
- `currency` (VARCHAR 3, default 'MXN')
- `net_amount` (FLOAT, nullable)
- `fee_amount` (FLOAT, nullable)
- `fee_percentage` (FLOAT, nullable)
- `origin` (VARCHAR 11, default 'direct_sale')
- `provider` (VARCHAR 12, default 'pey')
- `status` (VARCHAR 10, default 'pending', valores: pending, processing, confirmed, failed, expired, refunded, disputed, cancelled)
- `payment_method` (VARCHAR 50, nullable) — codi_qr, codi_link, payment_link, card, other
- `qr_code_url` (VARCHAR 500, nullable)
- `qr_code_data` (TEXT, nullable)
- `payment_url` (VARCHAR 500, nullable)
- `expires_at` (DATETIME, nullable)
- `customer_email` (VARCHAR 255, nullable)
- `customer_phone` (VARCHAR 50, nullable)
- `customer_name` (VARCHAR 255, nullable)
- `merchant_account` (VARCHAR 255, nullable)
- `merchant_name` (VARCHAR 255, nullable)
- `affiliate_network` (VARCHAR 100, nullable)
- `affiliate_product_id` (VARCHAR 100, nullable)
- `tracking_id` (VARCHAR 255, nullable, indexado)
- `subid` (VARCHAR 255, nullable)
- `confirmed_at` (DATETIME, nullable)
- `failed_at` (DATETIME, nullable)
- `failure_reason` (TEXT, nullable)
- `refunded_at` (DATETIME, nullable)
- `refund_reason` (TEXT, nullable)
- `idempotency_key` (VARCHAR 100, único, indexado)
- `reconciliation_status` (VARCHAR 50, default 'pending')
- `reconciliation_id` (UUID, nullable, FK a reconciliations)
- `provider_response` (JSON, default {})
- `provider_metadata` (JSON, default {})
- `provider_transaction_id` (VARCHAR 255, nullable, indexado)
- `provider_payment_link_id` (VARCHAR 255, nullable, indexado)
- `provider_codi_id` (VARCHAR 255, nullable, indexado)
- `client_reference_id` (VARCHAR 255, nullable, indexado)
- `is_simulated` (BOOLEAN, default False)
- `workspace_id` (UUID, FK a workspaces, no nulo)
- `id` (UUID, PK, auto)
- `created_at` (DATETIME, default CURRENT_TIMESTAMP)
- `updated_at` (DATETIME, default CURRENT_TIMESTAMP)

---

## 3. Arquitectura actual

### Flujo de datos completado (NEXUS-PAY-004 → NEXUS-PAY-005)

```
Usuario → /payments (frontend Payments.tsx)
  → api.payments.createCobro(data) → POST /api/v1/payments/cobros (backend)
    → Valida JWT + workspace_id
    → Crea Transaction con is_simulated=True
    → MockPeyService.create_payment() → datos simulados (external_id, qr_code_url, payment_url)
    → Retorna PaymentRequestResponse con is_simulated=True
  → Frontend muestra pantalla de confirmación con "[Simulado]"
  → api.payments.getCobro(reference) → GET /api/v1/payments/cobros/{reference}
    → Retorna TransactionResponse con is_simulado estable
  → api.payments.getTransactions() → GET /api/v1/payments/transactions
    → Retorna PaginatedTransactions filtrado por workspace

Endpoints eliminados (de NEXUS-PAY-004, ahora confirmados como Inexistentes):
- POST /api/v1/payments/reconcile → 404
- GET /api/v1/payments/connections → 404
- POST /api/v1/payments/connections/{id}/test → 404
```

---

## 4. Pendientes por Fase (NEXUS-PAY-005)

### Fase 2: Configuración segura de Pey
- Investigar documentación oficial: docs.pey.mx
- Verificar: URL base, autenticación Bearer, métodos HTTP, campos obligatorios
- Centralizar configuración: PEY_API_KEY, PEY_BASE_URL, PEY_ENVIRONMENT, PEY_WEBHOOK_SECRET
- Si no hay credenciales: continuar con mock, pero dejar explícito que real no está configurado

### Fase 3: Integración CoDi Push
- Implementar POST /codi/pn según contrato oficial
- Validar teléfono (10 dígitos MX), importe, expiración
- Manejar respuesta con transactionId y codiId
- No simular respuesta exitosa en modo real

### Fase 4: Payment Links
- Implementar POST /payment-link/create según contrato oficial
- Verificar: amount, successUrl, backUrl, clientReferenceId, metadata
- Flujo: crear enlace → mostrar URL → cliente paga → recibir webhook o consultar

### Fase 5: Webhooks reales de Pey
- Implementar POST /api/v1/webhooks/pey
- Validar firma, headers, timestamp, tolerancia temporal (5 min)
- Procesamiento: validar idempotencia, actualizar transacción y pedido
- Probar: firma válida/inválida, timestamp vencido, evento duplicado

### Fase 6: Webhook público sin dominio propio
- Determinar necesidad de dominio/HTTPS público
- Investigar Cloudflare Tunnel u opciones gratuitas
- No abrir puertos automáticamente
- Documentar configuración del túnel

### Fase 7: Consulta y conciliación
- Implementar consultas oficiales de Pey (get-transaction, get-co-di-qr-transactions)
- Conciliación interna: transacciones pendientes/confirmadas/fallidas/parciales
- Nunca convertir automáticamente pago no verificado en confirmado

### Fase 9: Frontend de pagos completo
- Distinguir CoDi Push vs Payment Links en UI
- Historial con filtros: pendiente, confirmado, fallido, expirado, simulado, real
- Mostrar datos del backend, no hardcodeados
- No confundir enlace creado con venta confirmada

### Fase 10: Dashboard y contabilidad
- Separar: solicitudes creadas, importe pendiente, pagos confirmados reales,
  pagos simulados, fallidos, parciales, ventas directas, comisiones afiliación
- Reglas: simulados no son ingresos, pendientes no son ventas, Payment Link no es venta
- Actualizar dashboard y servicios con datos persistidos

### Fase 11: Suite completa de pruebas
- Backend: health, DB, auth, CoDi Push, Payment Link, consulta, listado, validaciones, seguridad, multi-workspace, webhooks, idempotencia, conciliación, estados
- Frontend: build, TypeScript, linter, login, navegación, crear CoDi Push, crear Payment Link, copiar/abrir enlace, consultar estados, filtros, historial, errores, backend desconectado, sesión expirada, responsive
- E2E con mock: crear solicitud CoDi Push simulada, consultarla, crear Payment Link simulado, consultarlo, simular evento de pago, verificar actualización, comprobar idempotencia, comprobar dashboard, verificar modo simulado
- E2E con Pey real: solo con credenciales válidas y autorización

### Fase 12: Corregir todos los bloqueos
- Errores TypeScript
- Errores Recharts (ya corregidos: tooltipFormatter1/2 con value ?? 0)
- Build frontend
- Errores de importación
- Problemas de rutas
- Incompatibilidades API (ya resueltas)
- Configuración de variables de entorno
- Errores de persistencia
- Errores de pruebas
- Problemas de migraciones
- Problemas de aislamiento
- Errores del simulador

### Fase 13: Seguridad y protección
- JWT, autorización, aislamiento por workspace
- Validación de importes
- Idempotencia
- Secretos, webhooks, logs, CORS
- Exposición de errores
- Protección contra duplicados
- Integridad transaccional
- Mecanismo explícito de selección de entorno (desarrollo simulado vs integración real)

### Fase 14: Documentación final
- docs/ENTREGABLES/NEXUS-PAY-005/
- 13 documentos: AUDITORIA_INICIAL.md, ARQUITECTURA_PAGOS.md, INTEGRACION_CODI_PUSH.md, INTEGRACION_PAYMENT_LINKS.md, WEBHOOKS_Y_SEGURIDAD.md, MODELOS_Y_MIGRACIONES.md, FRONTEND_Y_DASHBOARD.md, RESULTADOS_PRUEBAS_BACKEND.md, RESULTADOS_PRUEBAS_FRONTEND.md, RESULTADOS_E2E.md, CONFIGURACION_ENTORNO.md, PENDIENTES_EXTERNOS.md, INFORME_FINAL.md

---

## 5. Clasificación final (pending verification)

Al completar NEXUS-PAY-005, la clasificación será una de:
- `COMPLETADO_INTEGRACION_REAL_VALIDADA` — si se integra Pey real y se validan transacciones E2E
- `COMPLETADO_FUNCIONAL_MOCK_REAL_PENDIENTE` — si el flujo mock funciona y la integración real está pendiente de credenciales
- `IMPLEMENTACION_PARCIAL` — si faltan componentes críticos
- `BLOQUEADO_POR_CREDENCIAS` — si falta PEY_API_KEY
- `BLOQUEADO_POR_PROVEEDOR` — si el proveedor no documenta algún mecanismo
- `BLOQUEADO_POR_ERROR_TECNICO` — si hay errores técnicos no resueltos

---

## 6. Comandos de inicio verificados

### Backend (PowerShell / CMD)
```powershell
cd /i/PROYECTOS/nexuscommerceIA/backend
python -m uvicorn "app.main:create_app" --factory --host 127.0.0.1 --port 8000
```

### Frontend
```powershell
cd /i/PROYECTOS/nexuscommerceIA
# Corregir .env si necesario:
# VITE_API_BASE_URL=http://localhost:8000/api/v1
npm install
npm run dev  # frontend en http://localhost:5173
```

### Flujo de uso
1. Iniciar sesión en `/login`
2. Navegar a "Pagos" en el sidebar
3. Ver listado de transacciones
4. Hacer clic en "Nuevo cobro"
5. Llenar formulario: importe, moneda, método, cliente, email, teléfono, expiración
6. Enviar — se crea cobro simulado con referencia y enlace
7. Ver pantalla de confirmación con indicador "[Simulado]"
8. Volver al listado para ver la transacción registrada

---

## 7. Integración Pey real (estado)

- `PEY_API_KEY` en `backend/.env`: **No configurada** (devuelve `None` al cargar config)
- `PeyAdapter` en `backend/app/integrations/pey_adapter.py`: Implementación completa de CoDi Push y Payment Links
- `get_pey_service()`: Retorna `MockPeyService()` (mock) al cargar desde `backend/`
- `get_pey_adapter()`: Retorna `PeyAdapter` real si `PEY_API_KEY` está configurada
- **Estado:** Integración real **pendiente** de credenciales

---

**Auditoría completada el 2026-12-17. Estado validado contra backend activo en http://127.0.0.1:8000.**