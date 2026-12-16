# NEXUS-CF-009-PRUEBA-D1

> Procedimiento de validación end-to-end en base de datos de pruebas D1.
> Fase de prototipo aislado. No tocar producción.

## Paso 1: Crear base de datos de pruebas en D1

```bash
wrangler d1 create nexus-db-test
```

Esto devuelve un `database_id`. Anótalo.

## Paso 2: Actualizar wrangler.toml para pruebas

Editar `wrangler.toml` y poner el `database_id` real en el binding `DB` (solo para el entorno de pruebas; no tocar producción):

```toml
[[d1_databases]]
binding = "DB"
database_name = "nexus-db-test"
database_id = "<ID_DEVUELTO_EN_PASO_1>"
```

## Paso 3: Ejecutar el esquema en D1 de pruebas

```bash
wrangler d1 execute nexus-db-test --remote --file=scripts/d1_schema.sql
```

Verificar que las tablas se crearon:

```bash
wrangler d1 execute nexus-db-test --remote --command="SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
```

## Paso 4: Ejecutar el importador sobre la copia de SQLite

```bash
python scripts/import_to_d1.py backend/nexus_test.db --output scripts/d1_import_test.sql
```

Esto genera `scripts/d1_import_test.sql` con los `INSERT OR IGNORE` listos para D1.

## Paso 5: Ejecutar el SQL generado contra D1 de pruebas

```bash
wrangler d1 execute nexus-db-test --remote --file=scripts/d1_import_test.sql
```

## Paso 6: Obtener conteos de D1 para verificación

Generar un JSON con los conteos por tabla desde D1. Ejemplo (completa con todas las tablas):

```bash
wrangler d1 execute nexus-db-test --remote --command="SELECT 'users', COUNT(*) FROM users UNION ALL SELECT 'workspaces', COUNT(*) FROM workspaces UNION ALL SELECT 'transactions', COUNT(*) FROM transactions;"
```

Guarda el resultado en `scripts/d1_counts.json` con formato:

```json
{
  "users": 4,
  "workspaces": 4,
  "user_workspace": 4,
  "transactions": 9
}
```

## Paso 7: Ejecutar verificación de integridad

```bash
python scripts/verify_d1_import.py backend/nexus_test.db scripts/d1_counts.json --output scripts/verification_report.txt
```

Revisar `scripts/verification_report.txt`. Todas las tablas deben mostrar `OK`.

## Paso 8: Validar consultas críticas en D1

Ejecutar consultas representativas de la aplicación contra D1 de pruebas:

```bash
# Login: buscar usuario por email
wrangler d1 execute nexus-db-test --remote --command="SELECT * FROM users WHERE email='usuario@prueba.com';"

# Transacciones por workspace
wrangler d1 execute nexus-db-test --remote --command="SELECT COUNT(*) FROM transactions WHERE workspace_id='6d51532a168f4315a3abe01996931e5e';"

# Integridad de claves foráneas
wrangler d1 execute nexus-db-test --remote --command="SELECT COUNT(*) FROM user_workspace uw LEFT JOIN users u ON uw.user_id = u.id WHERE u.id IS NULL;"
```

## Criterios de aprobación para migración definitiva

1. Todos los conteos coinciden entre SQLite (copia) y D1 de pruebas.
2. No hay claves foráneas rotas.
3. Las consultas críticas (login, transacciones, workspaces) retornan los datos esperados.
4. El informe de verificación muestra `TODAS LAS TABLAS COINCIDEN`.

Solo si se cumplen todos los criterios, presentar los informes para solicitud de aprobación de migración definitiva.

## Archivos generados en este prototipo

| Archivo | Descripción |
|---------|-------------|
| `scripts/import_to_d1.py` | Importador SQLite → SQL para D1 |
| `scripts/d1_import_test.sql` | SQL generado (resultado del importador sobre copia de prueba) |
| `scripts/verify_d1_import.py` | Verificador de integridad SQLite vs D1 |
| `scripts/verification_report.txt` | Informe de verificación (se genera al ejecutar el verificador) |
| `backend/nexus_test.db` | Copia de prueba de SQLite (no es producción) |

## Limitaciones de este prototipo

- No se ejecutó `wrangler` (requiere credenciales de Cloudflare que no están disponibles en este entorno).
- Los pasos 1, 3, 5, 6 y 8 deben ejecutarlos tú en tu máquina con `wrangler` autenticado.
- No se eliminó ni modificó `backend/nexus.db` (producción intacta).
