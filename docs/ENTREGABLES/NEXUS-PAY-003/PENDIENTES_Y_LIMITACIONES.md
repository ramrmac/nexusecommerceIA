# Pendientes y Limitaciones - NEXUS-PAY-003

## Pendientes Críticas (Bloquean integración real)

### 1. Credenciales Pey no configuradas
- **Estado**: `PEY_API_KEY` y `PEY_WEBHOOK_SECRET` son `None` en config.py
- **Impacto**: Impide todas las llamadas reales a la API Pey
- **Acción**: Solicitar credenciales en portal desarrolladores.pey.mx
- **Fecha identificada**: 2026-12-15

### 2. Sandbox Pey no probado
- **Estado**: Sin tests reales contra `https://api.sandbox.pey.mx`
- **Impacto**: No se puede validar flujo end-to-end con API real
- **Acción**: Obtener API key sandbox y configurar `PEY_SANDBOX=true`
- **Acción**: Ejecutar `python -m pytest tests/ -k codi_or_paymentlink -v`

### 3. Webhook público no configurado
- **Estado**: Requiere URL HTTPS pública (ngrok/tunnel)
- **Impacto**: Webhooks reales no pueden ser recibidos
- **Acción**: Configurar túnel y registrar webhook en dashboard Pey
- **Comando sugerido**: `ngrok http 8000` y configurar URL en Pey dashboard

## Limitaciones Técnicas

### 1. Sin QR en ningún flujo
- **Restricción**: NEXUS-PAY-003 prohíbe absolutamente QR en esta fase
- **Impacto**: No generar `codi://` URLs, imágenes QR, ni cadenas de escaneo
- **Validación**: Revisar `IMPLEMENTACION_CODI_PUSH.md` y `IMPLEMENTACION_PAYMENT_LINKS.md` para confirmar ausencia de QR

### 2. Integración solo mock
- **Estado**: 59/59 tests unitarios y 8/8 tests E2E usan MockPeyService
- **Impacto**: No hay validación contra API Pey real
- **Riesgo**: Behavior podría diferir en producción

### 3. Webhook requiere validación doble
- **Firma HMAC-SHA256** + **timestamp ±5 min** deben pasar ambos
- **Fallo en uno**: Rechazo inmediato, no se procesa evento
- **Impacto**: Errores de configuración de PEY_WEBHOOK_SECRET causan rechazo de todos los webhooks

### 3. Frontend en placeholder
- **Estado**: 10 páginas de pagos/webhooks son `PlaceholderPage` en `App.tsx`
- **Impacto**: UI funcional pero sin experiencia de usuario completada
- **Próximo paso**: Implementar `Payments.tsx`, `Transactions.tsx`, etc.

## Limitaciones de Negocio

### 1. Sin cobros reales sin autorización
- **Regla**: "No realices cobros reales sin autorización expresa del usuario"
- **Cumplimiento**: Total - el sistema nunca procesa pagos reales sin consentimiento

### 2. Aislamiento multi-organización
- **Estado**: Implementado en modelos y endpoints
- **Validación**: Tests `test_isolacion_organizacion` pasan
- **Limitación**: Solo un workspace por usuario en tests actuales

### 3. Rate limit no probado en real
- **Estado**: Manejo de HTTP 429 implementado, pero sin test contra API real
- **Patbackoff**: Implementado en adapter con retry exponencial

### 4. Expiración de pagos
- **Mínimo**: 360 segundos (6 minutos) en CoDi Push
- **Comportamiento**: Transacción EXPIRED después de expiration_seconds si no hay webhook

## Lista de Verificación para Desbloqueo

### Para pasar de `INTEGRACION_IMPLEMENTADA_NO_VERIFICADA` a `INTEGRACION_REAL_VERIFICADA`:

- [ ] Obtener `PEY_API_KEY` del portal Pey
- [ ] Obtener `PEY_WEBHOOK_SECRET` del portal Pey
- [ ] Configurar variables en `.env` del backend
- [ ] Probar `create_codi_push` con API real sandbox
- [ ] Probar `create_payment_link` con API real sandbox
- [ ] Recibir y procesar `codi.pn.payment_received` webhook real
- [ ] Recibir y procesar `payment_link.status_updated` webhook real
- [ ] Validar firma HMAC en webhooks reales
- [ ] Probar flujo end-to-end completo (crear → webhook → actualizar pedido)
- [ ] Clasificar informe final como `INTEGRACION_REAL_VERIFICADA`

## Registro de Checkpoints

| Checkpoint | Descripción | Fecha |
|------------|-------------|-------|
| CP-001 | Inspección inicial NEXUS-PAY-001/002 | 2026-12-15 |
| CP-002 | Adaptador Pey creado (CoDI Push) | 2026-12-15 |
| CP-003 | Webhook Standard Webhooks implementado | 2026-12-15 |
| CP-004 | Endpoint Payment Links creado | 2026-12-15 |
| CP-005 | Pruebas unitarias CoDi Push (11 tests) | 2026-12-15 |
| CP-006 | Pruebas unitarias Payment Links (8 tests) | 2026-12-15 |
| CP-007 | Pruebas webhook (7 tests) | 2026-12-15 |
| CP-008 | Informe final y entregables | 2026-12-15 |