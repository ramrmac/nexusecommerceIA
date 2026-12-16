# MODELOS Y MIGRACIONES — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  

---

## 1. Auditoría del modelo Transaction (estado actual)

### 1.1 Columnas verificadas en SQLite (backend en vivo)

La tabla `transactions` tiene 63 columnas definidas. Las más relevantes para pagos:

| Campo | Tipo | Nullable | Default | Descripción |
|-------|------|----------|---------|
| `id` | UUID | No | PK, auto |
| `reference` | VARCHAR(100) | No | Único, indexado |
| `external_id` | VARCHAR(255) | Sí | external_id del proveedor |
| `amount` | FLOAT | No | Importe |
| `currency` | VARCHAR(3) | No | default 'MXN' |
| `status` | VARCHAR(10) | No | default 'pending' |
| `payment_method` | VARCHAR(50) | Sí | codi_qr, codi_link, payment_link, card, other |
| `qr_code_url` | VARCHAR(500) | Sí | URL del QR |
| `payment_url` | VARCHAR(500) | Sí | URL de pago |
| `expires_at` | DATETIME | Sí | Fecha de expiración |
| `is_simulated` | BOOLEAN | No | default **False** |
| `workspace_id` | UUID | No | FK a workspaces |
| `provider` | VARCHAR(12) | No | default 'pey' |
| `provider_transaction_id` | VARCHAR(255) | Sí | ID del proveedor |
| `provider_payment_link_id` | VARCHAR(255) | Sí | ID del Payment Link |
| `provider_codi_id` | VARCHAR(255) | Sí | ID CoDi |
| `client_reference_id` | VARCHAR(255) | Sí | clientReferenceId |

### 1.2 Campos añadidos en NEXUS-PAY-004/005

| Campo | Añadido en | Propósito |
|-------|------------|-----------|
| `is_simulated` | NEXUS-PAY-004 | Marcar transacciones mock vs real |
| `provider_transaction_id` | NEXUS-PAY-003 | ID del proveedor Pey |
| `provider_payment_link_id` | NEXUS-PAY-005 | ID del Payment Link |
| `provider_codi_id` | NEXUS-PAY-003 | ID CoDi |
| `client_reference_id` | NEXUS-PAY-003 | clientReferenceId oficial |

### 1.2 Migraciones pendientes

Dado que el modelo ya existe en producción (SQLite con datos), **no se recomienda crear migraciones que rompan la integridad**. En su lugar:

| Necesidad | Enfoque |
|-----------|---------|
| Añadir nuevo campo opcional | Añadir columna `NULLable` sin default |
| Cambiar default de `is_simulated` | `UPDATE transaction SET is_simulated = True WHERE is_simulated IS NULL` |
| Quitar campo | No recomendado (pérdida de datos) → dejar columna pero ocultarla en la API |

### 1.3 Migración de ejemplo (Añadir campo opcional)

Si futuras necesidades requieren añadir un campo `Nota` al transaction:

```python
# Alembic-style migration (no ejecutar directamente sobre SQLite vivo)
op.add_column("transactions", sa.Column("nota", String(255), nullable=True))
# Datos existentes quedan intactos; el campo aparecerá en API como null
```

### 1.4 Integridad de datos

- **Nunca** `REINITIALIZE` `nexus.db` sobre la marcha
- **Siempre** hacer `backup` antes de cualquier cambio estructural
- **Usar** `op.execute("SELECT * FROM transactions LIMIT 1")` para verificar integridad post-cambio
- **Nunca** `DELETE` columnas que contengan datos históricos de pagos

---

## 2. Modelo WebhookEvent (validado)

| Campo | Tipo | Nullable | Default | Descripción |
|-------|------|----------|---------|
| `event_id` | String(255) | No | PK, único, indexado |
| `event_type` | String(100) | No | `codi.pn.payment_received` o `payment_link.status_updated` |
| `provider` | String(12) | No | default 'pey' |
| `payload` | JSON | No | Body completo de la petición POST |
| `received_at` | DateTime | No | `default=datetime.utcnow` |
| `processed_at` | DateTime | Sí | — |
| `status` | Enum | No | `received/validated/processed/failed/duplicate/ignored` |
| `signature` | String(500) | Sí | Firma HMAC recibida |
| `signature_valid` | Boolean | Sí | `True/False` |
| `timestamp_valid` | Boolean | Sí | ¿Timestamp dentro de tolerancia? |
| `error_message` | Text | Sí | Descripción si falló validación |
| `retry_count` | Integer | No | default 0 |
| `max_retries` | Integer | No | default 3 |
| `transaction_id` | UUID | Sí | FK a `transactions.id` (nullable) |
| `workspace_id` | UUID | No | FK a `workspaces.id` |

### 5. Modelo Reconciliation (validado)

| Campo | Tipo | Nullable | Default | Descripción |
|-------|------|----------|---------|
| `internal_transaction_id` | UUID (nullable) | Sí | FK a `transactions.id` |
| `external_transaction_id` | String(255) | Sí | ID del proveedor |
| `internal_amount` | FLOAT | No | Importe interno |
| `external_amount` | FLOAT | No | Importe del proveedor |
| `difference` | FLOAT | No | `diferencia = external - internal` (default 0.0) |
| `status` | Enum | No | `pending/matched/partial/mismatch/manual_review/resolved` |
| `match_type` | String(50) | No | `exact/fuzzy/manual` |
| `confidence` | Float | No | default 0.0 (0-1) |
| `resolved_at` | DateTime (nullable) | — |
| `resolved_by` | UUID (nullable) | — |
| `resolution_notes` | Text (nullable) | — |
| `provider` | String(12) | No | default 'pey' |
| `provider_batch_id` | String(100) | Sí | ID lote del proveedor |
| `provider_settlement_date` | DateTime (nullable) | — |
| `meta` | JSON (default {}) | — |

---

## 6. Migración segura sobre SQLite existente

Dado que ya hay datos en `nexus.db`, cualquier migración nueva debe seguir estas reglas:

1. **Nunca** usar `op.drop_column()` sobre columnas con datos
2. **Nunca** usar `op.alter_column()` para cambiar `NOT NULL` a `NULL` si hay filas con `NULL` esperadas (revisar primero)
3. **Siempre** probar migraciones sobre copia de seguridad `cp nexus.db nexus_backup.db`
4. **Usar** `op.add_column()` para nuevos campos (son seguros, no afectan datos existentes)
5. **Usar** `op.execute("UPDATE table SET campo = valor WHERE campo IS NULL")` antes de poner `NOT NULL`

### Ejemplo práctico: Añadir `nota` opcional a Transaction

```python
# Paso 1: Añadir columna (seguro, no afecta datos)
op.add_column("transactions", sa.Column("nota", String(255), nullable=True))

# Paso 2: Opcional - poblar valor por defecto sobre filas existentes
# op.execute("UPDATE transactions SET nota = 'N/A' WHERE nota IS NULL")

# Paso 3: Verificar integridad
with Session() as session:
    count = session.query(Transaction).count()
    print(f"Filas totales: {count}")
    # Verificar que no hay filas rotas
    broken = session.query(Transaction).filter(Transaction.id == None).count()
    print(f"Filas rotas: {broken}")
```

---

## 7. Migraciones recomendadas para NEXUS-PAY-005

| Necesidad | Migración recomendada | Riesgo |
|-----------|----------------------|--------|
| Añadir `is_simulated` (ya existe) | Ninguna — ya está en modelo y BD | Ningún riesgo |
| Añadir `provider_payment_link_id` | `op.add_column("transactions", sa.Column("provider_payment_link_id", String(255), nullable=True))` | Bajo |
| Añadir `provider_codi_id` | `op.add_column("transactions", sa.Column("provider_codi_id", String(255), nullable=True))` | Bajo |
| Añadir control de webhooks | `op.add_column("webhook_events", sa.Column("retry_count", Integer, default=0))` | Bajo |
| Cambiar default de `status` en Transaction | `op.execute("UPDATE transactions SET status = 'pending' WHERE status IS NULL")` → `op.alter_column("transactions", "status", nullable=False)` | Medio (requiere fila limpia) |

---

## 8. Migraciones desaconsejadas

| Migración | Riesgo |
|-----------|--------|
| `op.drop_column("transactions", "external_id")` | Pérdida irreversible de identificador externo |
| `op.alter_column("transactions", "status", nullable=False)` sin antes limpiar Nulos | Error deruntime al aplicar sobre datos sucios |
| `op.execute("DELETE FROM webhook_events")` | Pérdida de historial de webhooks |
| `op.execute("DELETE FROM transactions")` | Pérdida completa de historial de pagos |

---

## 9. Migraciones aún no aplicadas (state check)

Basado en el estado actual del repositorio:

| Migración | Estado | Acción |
|-----------|--------|--------|
| `is_simulated` en Transaction | ✅ Aplicado (backend + BD) | — |
| `is_simulated` en Pydantic models | ✅ Aplicado (payments.py + types.ts) | — |
| Columnas `provider_payment_link_id`, `provider_codi_id` | ✅ Añadidas en BD y modelo | — |
| WebhookEvent modelo | ✅ Aplicado (already in models/payment.py) | — |
| Receptor `POST /api/v1/webhooks/pey` | ❌ Pendiente | Crear endpoint + seguridad |
| Migraciones de SQLite verificadas | ✅ Verificadas (63 columnas confirmadas) | — |

---

## 8. Checklist de migraciones por aplicar

| # | Migración | Estado | Quien aplica |
|---|-----------|--------|------------|
| 1 | Crear endpoint `POST /api/v1/webhooks/pey` | ❌ Pendiente | Desarrollador NEXUS-PAY-005 |
| 2 | Implementar `verify_webhook_signature()` | ❌ Pendiente | Desarrollador NEXUS-PAY-005 |
| 3 | Configurar `PEY_WEBHOOK_SECRET` en `.env` | ❌ Pendiente | Operaciones |
| 3 | Probar receptor webhook con eventos sandbox | ❌ Pendiente | QA / Desarrollador |
| 4 | Documentar flujo de webhook en docs/ | ❌ Pendiente | Documentador |
