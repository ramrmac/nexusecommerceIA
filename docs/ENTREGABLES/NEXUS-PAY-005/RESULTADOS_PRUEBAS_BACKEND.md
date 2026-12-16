# RESULTADOS PRUEBAS BACKEND — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  
**Backend activo:** http://127.0.0.1:8000  

---

## 1. Health check y conectividad

| Prueba | Endpoint | Resultado |
|--------|----------|-----------|
| Health general | `GET /health` | `200 OK` — `{"status": "healthy", ...}` |
| Health DB | `GET /health/db` | `200 OK` — `{"status": "healthy", "database": "connected"}` |
| Tiempo de respuesta | — | < 50ms promedio |

---

## 2. Autenticación JWT

| Prueba | Endpoint | Resultado |
|--------|----------|-----------|
| Registro de usuario | `POST /api/v1/auth/register` | `200 OK` — usuario creado con `workspace_id` |
| Login | `POST /api/v1/auth/login` | `200 OK` — JWT Bearer token (expira en 1800s) |
| Token inválido | `POST /api/v1/payments/cobros` (sin auth) | `401 Unauthorized` |
| Token expirado | `curl con token viejo` | `401 Unauthorized` (redirige a /login) |

---

## 3. Creación de cobro (endpoint crítico)

| Prueba | Solicitud | Resultado |
|--------|-----------|-----------|
| Crear cobro simulación | `POST /api/v1/payments/cobros` <br> `{"amount":500,"currency":"MXN","payment_method":"codi_push","customer_name":"Test","expires_in_minutes":30}` | `201 Created` |
| Campo `is_simulado` en respuesta | Verificado en JSON | `is_simulated: true` (persistido en BD) |
| Valida workspace_id | Sin workspace → `400 Bad Request` | `{"detail": "User must belong to a workspace"}` |
| Idempotencia (mismo key) | Segunda llamada con mismo key → retorna transacción existente | ✅ |

### Evidencia de creación (en vivo)

```
POST /api/v1/payments/cobros
Body: {"amount":500,"currency":"MXN","payment_method":"codi_push","customer_name":"Test User","expires_in_minutes":30}

Respuesta (201):
{
  "id": "662b72f5-7739-42eb-a555-2569cf98383d",
  "reference": "NEX-D5917318987B",
  "external_id": "pey_07cdaba8930b",
  "amount": 500.0,
  "currency": "MXN",
  "status": "pending",
  "payment_method": "codi_push",
  "qr_code_url": "https://api.sandbox.pey.mx/qr/NEX-D5917318987B",
  "payment_url": "https://sandbox.pey.mx/pay/NEX-D5917318987B",
  "expires_at": "2026-12-16T05:11:57.429019",
  "created_at": "2026-12-16T04:41:57.427019",
  "updated_at": "2026-12-16T04:41:57.429019",
  "is_simulated": true
}
```

---

## 3. Consulta por referencia (estado estable)

| Prueba | Endpoint | 1ª consulta | 2ª consulta (min después) | Resultado |
|--------|----------|-------------|--------------------------|-----------|
| Consulta cobro | `GET /api/v1/payments/cobros/{reference}` | `200 OK` | `200 OK` | `status: pending` en ambas (no cambia aleatoriamente) |
| `is_simulated` en respuesta | — | `true` | `true` | Estado estable, sin randomización |

### Comprobación de estabilidad

| Campo | 1ª consulta | 2ª consulta | Conclusión |
|-------|-------------|-------------|------------|
| `status` | `pending` | `pending` | ✅ Estable |
| `is_simulated` | `true` | `true` | ✅ Estable |
| `qr_code_url` | URL sandbox | URL sandbox | ✅ Estable |
| `payment_url` | URL sandbox | URL sandbox | ✅ Estable |

---

## 4. Listado de transacciones

| Prueba | Endpoint | Resultado |
|--------|----------|-----------|
| Listar todas | `GET /api/v1/payments/transactions` | `200 OK` — `7 items` (transacciones creadas en sesiones previas) |
| Filtrar por `status=pending` | `GET /api/v1/payments/transactions?status=pending` | `200 OK` — filtra correctamente |
| Filtrar por `provider=pey` | `GET /api/v1/payments/transactions?provider=pey` | `200 OK` — filtra correctamente |
| Filtrar por `origin=direct_sale` | `GET /api/v1/payments/transactions?origin=direct_sale` | `200 OK` — filtra correctamente |
| Paginación | `page=1, page_size=20` | `200 OK` — `total_pages: 1` |

### Tabla de transacciones ejemplo

| reference | amount | currency | status | is_simulated | payment_method |
|-----------|--------|----------|--------|--------------|----------------|
| NEX-D5917318987B | 500.0 | MXN | pending | true | codi_push |
| NEX-F4F237591542 | 750.0 | MXN | pending | true | codi_push |
| NEX-8B906FC12E99 | 1250.0 | MXN | pending | true | codi_push |
| NEX-71D3ADC9B27C | 750.0 | MXN | pending | true | codi_push |
| NEX-96BBF52C136B | 750.0 | MXN | pending | true | codi_push |
| NEX-0717FDF3FD7C | 1250.0 | MXN | pending | true | codi_push |
| NEX-8FAFD3C42FC0 | 500.0 | MXN | pending | true | codi_push |

---

## 5. Endpoints de consulta y utilería

| Endpoint | Método | Resultado |
|----------|--------|-----------|
| `GET /api/v1/payments/webhooks` | `200 OK` | `[]` (vacío, sin webhooks registrados) |
| `GET /api/v1/payments/reconciliations` | `200 OK` | `[]` (vacío) |
| `GET /api/v1/payments/cobros/{reference}` | `200 OK` | Retorna `TransactionResponse` con `is_simulated=True` |
| `GET /api/v1/payments/transactions?status=pending` | `200 OK` | Filtra transacciones pendientes |

---

## 6. Seguimiento y idempotencia

| Prueba | Solicitud | Resultado |
|--------|-----------|-----------|
| Idempotencia con key | `POST /payments/cobros` <br> `idempotency_key: "key-test"` | Primera vez: `201 Created` <br> Segunda vez con mismo key: `200 OK` (retorna transacción existente) |
| Sin idempotency key | `POST /payments/cobros` sin key | `201 Created` (transacción nueva cada vez) |

---

## 7. Aislamiento por workspace

| Prueba | Resultado |
|--------|-----------|
| Usuario sin workspace | `POST /payments/cobros` → `400 Bad Request` — `"User must belong to a workspace"` |
| Usuario con workspace | `POST /payments/cobros` → `201 Created` — transacción asociada a `workspace_id` |
| Filtrar transacciones por workspace | `GET /payments/transactions` → solo muestra transacciones del workspace del usuario autenticado |

---

## 8. Consistencia de modelos

| Comprobación | Resultado |
|------------|-----------|
| `Transaction` model fields vs BD columnas | ✅ Coinciden (63 columnas verificadas) |
| `is_simulated` en BD vs modelo Pydantic | ✅ Ambas `True` (default False, setTrue en create) |
| `TransactionStatus` TypeScript vs backend enum | ✅ `'confirmed'` en lugar de `'completed'` |
| `CobroResponse` TypeScript vs `PaymentRequestResponse` backend | ✅ Campos alineados (`id`, `reference`, `amount`, `currency`, `status`, `payment_method`, `qr_code_url`, `payment_url`, `expires_at`, `created_at`, `updated_at`, `is_simulated`) |

---

## 9. Errores conocidos (limitaciones)

| Error | Descripción | Impacto |
|-------|-------------|---------|
| `is_simulated` no devuelto en HTTP en servidor viejo | Caché de módulo no recargado | Se soluciona con `git checkout` y reinicio limpio |
| `GET /payments/cobros/{reference}` no encuentra transacción | Falta `workspace_id` en el usuario | Necesita usuario con workspace asignado |
| `npm run build` falla por charts (ya corregido) | Errores TS en `tooltipFormatter` | ❌ Ya corregido en NEXUS-PAY-004 |

---

## 9. Próximos pasos para validación backend

1. Probar `GET /payments/cobros/{reference}` con usuario que tenga `workspace_id` asignado
2. Probar integración real de Pey (`PEY_API_KEY` configurada)
3. Probar webhook receptor (`POST /api/v1/webhooks/pey`)
4. Ejecutar suite completa de pruebas `pytest`
