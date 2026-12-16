# NEXUS-CF-009-D1

> Fase: auditoría y diseño. No se migran ni eliminan datos de producción. Crear primero una base de datos de pruebas.

## Auditoría de SQLite existente

La base de datos de producción es `backend/nexus.db` (SQLite, ~651 KB). Sus modelos SQLAlchemy están en `backend/app/models/` (`user.py`, `sales.py`, `offer.py`, `payment.py`, `analytics.py`, `workflow.py`, `agent.py`, `market.py`, `approval.py`, `audit.py`, `conversation.py`, `research.py`).

### Observaciones del esquema SQLAlchemy
- Claves primarias: `UUID` (`uuid.uuid4()`), mapeadas con `postgresql.UUID(as_uuid=True)`.
- Timestamps: `created_at` / `updated_at` con `DateTime(timezone=True)` y `server_default=func.now()`.
- Soft delete: `SoftDeleteMixin` con `deleted_at` e `is_deleted`.
- Relaciones definidas con `ForeignKey` y `relationship` entre usuarios, workspaces, transacciones, ofertas, campañas, leads, aprobaciones, etc.

## Esquema D1 propuesto (`scripts/d1_schema.sql`)

Ya existe un archivo `scripts/d1_schema.sql` con tablas: `users`, `workspaces`, `user_workspace`, `api_keys`, `transactions`, y más. Todas las claves primarias son `BLOB PRIMARY KEY` (UUID como 16 bytes). Las fechas se almacenan como `TEXT`. Las relaciones usan `FOREIGN KEY` con `ON DELETE CASCADE` / `ON DELETE SET NULL`.

### Índices definidos en el esquema D1
- `idx_users_email` (unique), `idx_users_workspace`
- `idx_workspaces_slug`, `idx_workspaces_owner`
- `idx_api_keys_workspace`, `idx_api_keys_key_hash`
- Índices similares en `transactions`, `campaigns`, `leads`, `landing_pages`, `funnels`, `approvals`, etc.

## Evaluación de D1 vs necesidades de la aplicación

| Aspecto | Estado | Comentario |
|---------|--------|------------|
| Esquema | Parcial | `scripts/d1_schema.sql` existe pero no se ha verificado contra los modelos SQLAlchemy reales. |
| Relaciones | Soportadas | D1 soporta `FOREIGN KEY`, pero SQLite no las aplica estrictamente a menos que `PRAGMA foreign_keys = ON`. |
| Índices | Soportados | `CREATE INDEX` funciona en D1. |
| Transacciones | Parcial | D1 soporta transacciones vía `db.batch()`; el wrapper `D1Transaction` en `database_d1.py` debe probarse. |
| Migraciones | No vía Alembic | D1 no soporta Alembic. Las migraciones deben ser SQL plano ejecutado con `wrangler d1 execute --file=...`. |
| Consultas | Parcial | El driver D1 custom (`D1Dialect`) ejecuta SQL crudo; las consultas ORM complejas de SQLAlchemy pueden fallar. |
| Acceso desde Workers | Sí | Vía binding `[[d1_databases]]` en `wrangler.toml`, inyectado como `DB` en `workers_entry.py`. |

## Requisitos previos antes de usar D1 en producción

1. **Crear una base de datos de pruebas** (no tocar la de producción).
2. **Verificar que el esquema D1 coincida con los datos de SQLite** (tipos de columna, nombres, restricciones).
3. **Probar el driver D1 custom** con consultas reales de lectura y escritura.
4. **Probar transacciones** en D1 (commit/rollback).
5. **Verificar índices** y rendimiento de consultas críticas.

## Conclusión

D1 es técnicamente viable para esta aplicación, pero **no se debe migrar ni eliminar SQLite de producción** hasta que:
- Exista una base de datos de pruebas funcionando.
- El esquema D1 haya sido validado contra los datos reales.
- Se haya demostrado que el driver custom soporta todas las consultas necesarias.
