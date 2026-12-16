# NEXUS-CF-009-MIGRACION

> Fase: auditoría y diseño. No se migran datos de producción. Realizar primero una prueba con una copia de la base de datos.

## Corrección al procedimiento propuesto

**Está prohibido utilizar:**

```bash
wrangler d1 execute ... --command='.read scripts/migrate_to_d1.py'
```

El comando `.read` de `wrangler d1 execute` espera un archivo SQL, no un script Python. Ejecutar Python de esta manera no es compatible con D1.

## Diseño del importador compatible con D1

El importador debe ser un script Python independiente que:

1. **Lea el origen**: abra `backend/nexus.db` (SQLite) mediante `sqlite3` de la biblioteca estándar.
2. **Valide registros**: verifique que cada fila cumpla con las restricciones del esquema D1 (tipos, nulos, únicas, claves foráneas).
3. **Transforme tipos**:
   - `UUID` → `BLOB` (16 bytes) para claves primarias y foráneas.
   - `DateTime` → `TEXT` (ISO 8601).
   - JSON (`permissions`, `settings`, `steps`, `content`) → `TEXT` serializado.
   - `boolean` → `INTEGER` (0/1) para SQLite/D1.
4. **Respete relaciones**: migre en orden de dependencia (primero tablas sin foráneas, luego las que dependen de ellas).
5. **Mantenga identificadores**: preserve los UUID originales cuando sea posible.
6. **Registre errores**: loguee cada fila fallida con motivo, tabla y identificador.
7. **Evite duplicados**: verifique existencia por clave única antes de insertar (ej. `email` en `users`, `slug` en `workspaces`, `reference` en `transactions`).
8. **Compruebe integridad**: tras la migración, cuente filas por tabla y compare con el origen; valide claves foráneas rotas.
9. **Genere informe de resultados**: tabla resumen con filas leídas, insertadas, fallidas, duplicados omitidos, y errores detallados.

## Orden sugerido de migración (por dependencias de clave foránea)

1. `users` (sin foráneas, o foránea a sí misma)
2. `workspaces` (depende de `users` via `owner_id`)
3. `user_workspace` (depende de `users` y `workspaces`)
4. `api_keys` (depende de `users` y `workspaces`)
5. `campaigns` (depende de `workspaces`)
6. `leads` (depende de `workspaces`)
7. `transactions` (depende de `users`, `workspaces`)
8. `offers`, `approvals`, `landing_pages`, `funnels`, etc. (según dependencias reales)

## Prueba obligatoria

Antes de tocar producción:
1. Copiar `backend/nexus.db` a `backend/nexus_test.db`.
2. Ejecutar el importador contra la copia y una base de D1 de pruebas.
3. Comparar conteos e integridad entre la copia SQLite y la D1 de pruebas.
4. Solo si la prueba es exitosa, presentar el informe para aprobación de migración definitiva.

## Conclusión

El importador debe diseñarse y probarse sobre una copia de la base de datos. No se autoriza migración de datos de producción en esta fase.
