# NEXUS-CF-011-MIGRACION

> Procedimiento de migración de datos SQLite → D1 (validación en entorno de pruebas).

---

## 1. Principios

- **NO migrar datos de producción** hasta validar en D1 de pruebas
- **NO eliminar** `backend/nexus.db` (SQLite producción)
- Usar **copia de prueba**: `backend/nexus_test.db`
- Importador ya probado: `scripts/import_to_d1.py`

---

## 2. Importador: scripts/import_to_d1.py

**Funcionalidad verificada**:
- Lee SQLite origen (`sqlite3` stdlib)
- Orden topológico por FKs (users → workspaces → user_workspace → transactions...)
- Transforma tipos:
  - UUID string → hex (para BLOB)
  - Boolean → INTEGER (0/1)
  - datetime → TEXT ISO 8601
  - JSON (dict/list) → TEXT serializado
- `INSERT OR IGNORE` evita duplicados por PK/UNIQUE
- Genera informe: leídos, insertados, omitidos, errores
- Output: `scripts/d1_import_test.sql` (SQL listo para D1)

**Ejecución probada** (sobre copia `nexus_test.db`):
```
Total leídos:    21
Total insertados:21
Total omitidos:  0
Total errores:   0

users:            4 insertados
workspaces:       4 insertados
user_workspace:   4 insertados
transactions:     9 insertados
```

---

## 3. Procedimiento de Migración en Pruebas

### Paso 1: Crear D1 de Pruebas
```bash
wrangler d1 create nexus-db-test
# Anotar database_id devuelto
```

### Paso 2: Actualizar wrangler.toml (solo para test local)
```toml
# Temporal - solo para validación local
[[d1_databases]]
binding = "DB"
database_name = "nexus-db-test"
database_id = "<ID_DE_NEXUS_DB_TEST>"
```

### Paso 3: Aplicar Esquema
```bash
wrangler d1 execute nexus-db-test --remote --file=scripts/d1_schema.sql
# O usar migraciones versionadas:
wrangler d1 execute nexus-db-test --remote --file=scripts/migrations/0001_initial_schema.sql
```

### Paso 4: Verificar Tablas Creadas
```bash
wrangler d1 execute nexus-db-test --remote --command="SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
```

### Paso 5: Ejecutar Importador
```bash
python scripts/import_to_d1.py backend/nexus_test.db --output scripts/d1_import_test.sql
```

### Paso 6: Importar Datos a D1
```bash
wrangler d1 execute nexus-db-test --remote --file=scripts/d1_import_test.sql
```

### Paso 7: Verificar Integridad

Generar conteos en D1:
```bash
wrangler d1 execute nexus-db-test --remote --command="SELECT 'users', COUNT(*) FROM users UNION ALL SELECT 'workspaces', COUNT(*) FROM workspaces UNION ALL SELECT 'user_workspace', COUNT(*) FROM user_workspace UNION ALL SELECT 'transactions', COUNT(*) FROM transactions;"
```

Crear `scripts/d1_counts.json`:
```json
{
  "users": 4,
  "workspaces": 4,
  "user_workspace": 4,
  "transactions": 9
}
```

Ejecutar verificador:
```bash
python scripts/verify_d1_import.py backend/nexus_test.db scripts/d1_counts.json --output scripts/verification_report.txt
```

**Resultado esperado**: `TODAS LAS TABLAS COINCIDEN`

---

## 4. Validación de Consultas Críticas en D1 de Pruebas

```bash
# 1. Login - buscar usuario por email
wrangler d1 execute nexus-db-test --remote --command="SELECT id, email, full_name, hashed_password, role, status FROM users WHERE email='usuario@prueba.com';"

# 2. Workspace del usuario
wrangler d1 execute nexus-db-test --remote --command="SELECT w.* FROM workspaces w JOIN user_workspace uw ON w.id = uw.workspace_id WHERE uw.user_id = '5b4749ce24b347c38c4978f380603070';"

# 3. Transacciones por workspace
wrangler d1 execute nexus-db-test --remote --command="SELECT COUNT(*) FROM transactions WHERE workspace_id = '6d51532a168f4315a3abe01996931e5e';"

# 4. Integridad FK - user_workspace sin usuarios huérfanos
wrangler d1 execute nexus-db-test --remote --command="SELECT COUNT(*) FROM user_workspace uw LEFT JOIN users u ON uw.user_id = u.id WHERE u.id IS NULL;"

# 5. Health check DB
wrangler d1 execute nexus-db-test --remote --command="SELECT 1;"
```

---

## 5. Migración Definitiva (SOLO tras aprobación)

**Requisitos previos**:
- [ ] Verificación en D1 de pruebas: `TODAS LAS TABLAS COINCIDEN`
- [ ] Consultas críticas responden correctamente
- [ ] Aprobación explícita del usuario

**Procedimiento**:
1. Crear D1 producción (si no existe): `wrangler d1 create nexus-db`
2. Aplicar esquema/migraciones a D1 producción
3. Ejecutar importador sobre **copia de producción** (`cp backend/nexus.db backend/nexus_prod_copy.db`)
4. Importar SQL generado a D1 producción
5. Verificar integridad en producción
6. Actualizar `wrangler.toml` con `database_id` de producción
7. Deploy

**Rollback**: Mantener `backend/nexus.db` intacto. Si falla, el Worker sigue usando SQLite local en desarrollo.

---

## 6. Archivos Generados en Esta Fase

| Archivo | Descripción |
|---------|-------------|
| `scripts/import_to_d1.py` | Importador SQLite → SQL para D1 (probado) |
| `scripts/d1_import_test.sql` | SQL generado sobre copia de prueba |
| `scripts/verify_d1_import.py` | Verificador integridad SQLite vs D1 |
| `scripts/verification_report.txt` | Informe de verificación (se genera al ejecutar) |
| `backend/nexus_test.db` | Copia de prueba (NO producción) |

---

## 7. Checklist de Validación Pre-Migración

- [ ] D1 de pruebas creada (`nexus-db-test`)
- [ ] Esquema aplicado (`d1_schema.sql` o migraciones versionadas)
- [ ] Importador ejecutado sin errores
- [ ] SQL importado en D1 de pruebas
- [ ] Conteos coinciden (verification_report.txt = OK)
- [ ] Login funciona (consulta por email)
- [ ] Workspace isolation funciona (FKs íntegras)
- [ ] Transacciones consultables por workspace
- [ ] Health check DB responde
- [ ] Aprobación del usuario para migración definitiva