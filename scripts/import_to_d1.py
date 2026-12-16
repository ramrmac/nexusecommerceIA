#!/usr/bin/env python3
"""Importador compatible con Cloudflare D1.

Prototipo aislado: SOLO lee una copia de SQLite y genera SQL listo para
ejecutar en una base de datos de pruebas D1. No toca producción, no elimina
SQLite, no requiere estar dentro de un Worker.

Uso:
    python scripts/import_to_d1.py backend/nexus_test.db --output scripts/d1_import.sql

Luego ejecutar el SQL generado contra D1 de pruebas:
    wrangler d1 execute nexus-db-test --remote --file=scripts/d1_import.sql
"""

import argparse
import json
import os
import sqlite3
import sys
import uuid
from collections import defaultdict, deque
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Configuración de tablas y orden de migración (respeta dependencias FK)
# ---------------------------------------------------------------------------

# Tablas sin dependencias primero (orden topológico aproximado)
MIGRATION_ORDER: List[str] = [
    "users",
    "workspaces",
    "user_workspace",
    "api_keys",
    "campaigns",
    "leads",
    "transactions",
    "offers",
    "products",
    "affiliate_networks",
    "market_niches",
    "landing_pages",
    "funnels",
    "approvals",
    "workflows",
    "workflow_nodes",
    "workflow_edges",
    "workflow_executions",
    "conversations",
    "messages",
    "contacts",
    "chatbots",
    "agents",
    "agent_collaboration_edges",
    "webhook_events",
    "reconciliations",
]

# Columnas que contienen UUIDs y deben convertirse de str a hex/BLOB
UUID_COLUMNS: Dict[str, List[str]] = {
    "users": ["id"],
    "workspaces": ["id", "owner_id"],
    "user_workspace": ["user_id", "workspace_id"],
    "api_keys": ["id", "user_id", "workspace_id"],
    "campaigns": ["id", "workspace_id"],
    "leads": ["id", "assigned_to", "workspace_id"],
    "transactions": ["id"],
    "offers": ["id"],
    "products": ["id"],
    "affiliate_networks": ["id"],
    "market_niches": ["id", "workspace_id"],
    "landing_pages": ["id", "campaign_id", "workspace_id"],
    "funnels": ["id", "campaign_id", "workspace_id"],
    "approvals": ["id", "requester_id", "approver_id", "workspace_id"],
    "workflows": ["id", "workspace_id"],
    "workflow_nodes": ["id", "workflow_id"],
    "workflow_edges": ["id", "workflow_id"],
    "workflow_executions": ["id", "workflow_id"],
    "conversations": ["id", "workspace_id"],
    "messages": ["id", "conversation_id"],
    "contacts": ["id", "workspace_id"],
    "chatbots": ["id", "workspace_id"],
    "agents": ["id", "workspace_id"],
    "agent_collaboration_edges": ["id", "agent_id", "collaborator_id"],
    "webhook_events": ["id"],
    "reconciliations": ["id"],
}

# Columnas JSON que deben serializarse a TEXT
JSON_COLUMNS: Dict[str, List[str]] = {
    "users": ["permissions"],
    "workspaces": ["settings"],
    "api_keys": ["scopes"],
    "market_niches": ["metadata"],
    "landing_pages": ["content"],
    "funnels": ["steps"],
    "approvals": [],
    "workflows": [],
    # Añadir más según esquema real
}

# Columnas boolean -> INTEGER (0/1)
BOOL_COLUMNS: Dict[str, List[str]] = {
    "users": ["email_verified", "is_deleted"],
    "workspaces": ["is_active"],
    "api_keys": ["is_active"],
}

# Columnas de fecha/hora que deben ir como TEXT ISO 8601
TIMESTAMP_COLUMNS: Dict[str, List[str]] = {
    "users": ["created_at", "updated_at", "last_login"],
    "workspaces": ["created_at", "updated_at"],
    "campaigns": ["created_at", "updated_at", "start_date", "end_date"],
    "leads": ["created_at", "updated_at"],
    "transactions": ["created_at", "updated_at"],
    "approvals": ["created_at", "updated_at"],
}


class ImportResult:
    """Informe de resultados del importador."""

    def __init__(self):
        self.tables: Dict[str, Dict[str, int]] = defaultdict(
            lambda: {"read": 0, "inserted": 0, "skipped_duplicate": 0, "errors": 0}
        )
        self.errors: List[Dict[str, Any]] = []
        self.total_read = 0
        self.total_inserted = 0
        self.total_skipped = 0
        self.total_errors = 0

    def add_error(self, table: str, row_id: Any, reason: str):
        self.errors.append({"table": table, "row_id": str(row_id), "reason": reason})
        self.tables[table]["errors"] += 1
        self.total_errors += 1

    def summary(self) -> str:
        lines = [
            "=== INFORME DE IMPORTACIÓN A D1 ===",
            f"Total leídos:    {self.total_read}",
            f"Total insertados:{self.total_inserted}",
            f"Total omitidos (duplicados): {self.total_skipped}",
            f"Total errores:   {self.total_errors}",
            "",
            "Por tabla:",
        ]
        for table in MIGRATION_ORDER:
            if table not in self.tables:
                continue
            t = self.tables[table]
            lines.append(
                f"  {table:30s} read={t['read']:5d} "
                f"inserted={t['inserted']:5d} "
                f"skipped={t['skipped_duplicate']:5d} "
                f"errors={t['errors']:5d}"
            )
        if self.errors:
            lines.append("")
            lines.append("Errores detallados (primeros 20):")
            for e in self.errors[:20]:
                lines.append(f"  [{e['table']}] id={e['row_id']}: {e['reason']}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Transformación de tipos
# ---------------------------------------------------------------------------

def uuid_to_blob(value: Any) -> Optional[str]:
    """Convierte un UUID (str o bytes) a su representación hex para D1 BLOB."""
    if value is None or value == "":
        return None
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, str):
        # Validar que sea UUID válido
        try:
            return uuid.UUID(value).hex
        except (ValueError, AttributeError):
            return value  # Si no es UUID, devolver tal cual
    return str(value)


def to_iso_text(value: Any) -> Optional[str]:
    """Convierte datetime/date/str a TEXT ISO 8601."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def bool_to_int(value: Any) -> int:
    """Convierte booleano a INTEGER (0/1)."""
    if value is None:
        return 0
    if isinstance(value, bool):
        return 1 if value else 0
    if isinstance(value, (int, float)):
        return 1 if value else 0
    if isinstance(value, str):
        return 1 if value.lower() in ("1", "true", "yes", "on") else 0
    return 0


def transform_value(column: str, value: Any, table: str) -> Any:
    """Transforma un valor individual según el tipo de columna."""
    if value is None:
        return None

    # UUID columns -> hex string for BLOB
    if column in UUID_COLUMNS.get(table, []):
        return uuid_to_blob(value)

    # Timestamp columns -> ISO TEXT
    if column in TIMESTAMP_COLUMNS.get(table, []):
        return to_iso_text(value)

    # Boolean -> INTEGER
    if column in BOOL_COLUMNS.get(table, []):
        return bool_to_int(value)

    # JSON columns -> serialized TEXT
    if column in JSON_COLUMNS.get(table, []):
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False)
        if isinstance(value, str):
            # Validar que sea JSON válido, si no, devolver tal cual
            try:
                json.loads(value)
                return value
            except (json.JSONDecodeError, TypeError):
                return value
        return str(value)

    return value


def transform_row(row: Dict[str, Any], table: str) -> Dict[str, Any]:
    """Transforma todos los valores de una fila según el esquema D1."""
    transformed = {}
    for column, value in row.items():
        transformed[column] = transform_value(column, value, table)
    return transformed


# ---------------------------------------------------------------------------
# Lectura de SQLite
# ---------------------------------------------------------------------------

def get_sqlite_tables(conn: sqlite3.Connection) -> List[str]:
    """Obtiene lista de tablas existentes en SQLite."""
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )
    return [row[0] for row in cur.fetchall()]


def get_table_columns(conn: sqlite3.Connection, table: str) -> List[str]:
    """Obtiene nombres de columnas de una tabla."""
    cur = conn.cursor()
    cur.execute(f'PRAGMA table_info("{table}")')
    return [row[1] for row in cur.fetchall()]


def read_table_rows(
    conn: sqlite3.Connection, table: str, columns: List[str]
) -> List[Dict[str, Any]]:
    """Lee todas las filas de una tabla como diccionarios."""
    cur = conn.cursor()
    cols_str = ", ".join(f'"{c}"' for c in columns)
    cur.execute(f'SELECT {cols_str} FROM "{table}"')
    rows = []
    for row in cur.fetchall():
        rows.append(dict(zip(columns, row)))
    return rows


# ---------------------------------------------------------------------------
# Generación de SQL para D1
# ---------------------------------------------------------------------------

def quote_ident(name: str) -> str:
    return f'"{name}"'


def sql_value(value: Any) -> str:
    """Convierte un valor Python a su literal SQL para D1."""
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, (datetime, date)):
        return f"'{value.isoformat()}'"
    if isinstance(value, str):
        escaped = value.replace("'", "''")
        return f"'{escaped}'"
    if isinstance(value, bytes):
        # Hex string para BLOB
        return f"x'{value.hex()}'"
    return f"'{str(value)}'"


def generate_insert_sql(
    table: str, columns: List[str], rows: List[Dict[str, Any]]
) -> str:
    """Genera sentencias INSERT para D1 con evitación de duplicados."""
    if not rows:
        return ""

    cols_str = ", ".join(quote_ident(c) for c in columns)
    statements = []
    for row in rows:
        values = [sql_value(row.get(c)) for c in columns]
        vals_str = ", ".join(values)
        # Usar INSERT OR IGNORE para evitar duplicados por clave única/PK
        statements.append(
            f"INSERT OR IGNORE INTO {quote_ident(table)} ({cols_str}) VALUES ({vals_str});"
        )
    return "\n".join(statements) + "\n"


# ---------------------------------------------------------------------------
# Orden topológico por dependencias de clave foránea
# ---------------------------------------------------------------------------

def topological_order(
    tables: List[str], dependencies: Dict[str, List[str]]
) -> List[str]:
    """Devuelve tablas en orden que respeta dependencias FK."""
    # Solo considerar tablas que existen
    existing = set(tables)
    deps = {t: [d for d in dependencies.get(t, []) if d in existing] for t in existing}

    # Kahn's algorithm
    in_degree = {t: 0 for t in existing}
    for t in existing:
        for d in deps[t]:
            in_degree[t] += 1  # t depende de d

    # Invertir: quien es dependido tiene arista hacia quien depende
    # Reconstruir: para cada t, sus dependencias deben ir primero
    graph: Dict[str, List[str]] = defaultdict(list)
    indeg = {t: 0 for t in existing}
    for t in existing:
        for d in deps[t]:
            graph[d].append(t)
            indeg[t] += 1

    queue = deque([t for t in existing if indeg[t] == 0])
    result = []
    while queue:
        node = queue.popleft()
        result.append(node)
        for m in graph[node]:
            indeg[m] -= 1
            if indeg[m] == 0:
                queue.append(m)

    # Añadir las que quedan (ciclos) al final usando MIGRATION_ORDER como desempate
    remaining = [t for t in existing if t not in result]
    remaining.sort(key=lambda t: MIGRATION_ORDER.index(t) if t in MIGRATION_ORDER else 999)
    result.extend(remaining)
    return result


# Dependencias conocidas de FK (tabla -> tablas de las que depende)
FK_DEPENDENCIES: Dict[str, List[str]] = {
    "user_workspace": ["users", "workspaces"],
    "api_keys": ["users", "workspaces"],
    "campaigns": ["workspaces"],
    "leads": ["workspaces"],
    "landing_pages": ["campaigns", "workspaces"],
    "funnels": ["campaigns", "workspaces"],
    "approvals": ["users", "workspaces"],
    "market_niches": ["workspaces"],
    "transactions": ["users", "workspaces"],
    "workflows": ["workspaces"],
    "workflow_nodes": ["workflows"],
    "workflow_edges": ["workflows"],
    "workflow_executions": ["workflows"],
    "conversations": ["workspaces"],
    "messages": ["conversations"],
    "contacts": ["workspaces"],
    "chatbots": ["workspaces"],
    "agents": ["workspaces"],
    "agent_collaboration_edges": ["agents"],
}


# ---------------------------------------------------------------------------
# Importador principal
# ---------------------------------------------------------------------------

class D1Importer:
    def __init__(self, sqlite_path: str, output_path: str):
        self.sqlite_path = sqlite_path
        self.output_path = output_path
        self.result = ImportResult()
        self.statements: List[str] = []

    def run(self) -> int:
        if not os.path.exists(self.sqlite_path):
            print(f"[ERR] Archivo SQLite no encontrado: {self.sqlite_path}")
            return 1

        print(f"[LEER] Leyendo SQLite: {self.sqlite_path}")
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row

        try:
            all_tables = get_sqlite_tables(conn)
            print(f"   Tablas encontradas en SQLite: {len(all_tables)}")

            # Filtrar solo tablas que tenemos en el mapeo
            tables_to_migrate = [t for t in all_tables if t in MIGRATION_ORDER]
            tables_to_migrate = topological_order(tables_to_migrate, FK_DEPENDENCIES)

            print(f"   Tablas a migrar (orden topológico): {len(tables_to_migrate)}")

            for table in tables_to_migrate:
                self._migrate_table(conn, table)

        finally:
            conn.close()

        # Escribir SQL de salida
        sql_output = "\n".join(self.statements)
        with open(self.output_path, "w", encoding="utf-8") as f:
            f.write("-- Importación generada por scripts/import_to_d1.py\n")
            f.write(f"-- Origen: {self.sqlite_path}\n")
            f.write("-- Ejecutar: wrangler d1 execute <db> --remote --file=<este archivo>\n\n")
            f.write(sql_output)

        print(f"\n[SQL] SQL generado en: {self.output_path}")
        print(self.result.summary())
        return 0 if self.result.total_errors == 0 else 0  # No fallar por errores de filas

    def _migrate_table(self, conn: sqlite3.Connection, table: str):
        print(f"\n[TABLA] Procesando tabla: {table}")
        columns = get_table_columns(conn, table)
        if not columns:
            print(f"   [WARN]  Sin columnas, saltando")
            return

        rows = read_table_rows(conn, table, columns)
        self.result.tables[table]["read"] = len(rows)
        self.result.total_read += len(rows)

        if not rows:
            print(f"   [SKIP]  Vacía, saltando")
            return

        # Transformar tipos
        transformed_rows = [transform_row(dict(r), table) for r in rows]

        # Detectar duplicados por clave primaria (primera columna UUID o 'id')
        pk_column = columns[0] if columns else "id"
        seen_ids = set()
        unique_rows = []
        for row in transformed_rows:
            row_id = row.get(pk_column)
            if row_id is None:
                unique_rows.append(row)
                continue
            if row_id in seen_ids:
                self.result.tables[table]["skipped_duplicate"] += 1
                self.result.total_skipped += 1
                self.result.add_error(table, row_id, "ID duplicado en origen")
                continue
            seen_ids.add(row_id)
            unique_rows.append(row)

        # Generar SQL
        sql = generate_insert_sql(table, columns, unique_rows)
        if sql:
            self.statements.append(f"-- Tabla: {table} ({len(unique_rows)} filas)\n{sql}")

        self.result.tables[table]["inserted"] = len(unique_rows)
        self.result.total_inserted += len(unique_rows)
        print(f"   [OK] {len(unique_rows)} filas preparadas para INSERT")


def main():
    parser = argparse.ArgumentParser(description="Importador SQLite -> D1 (prototipo aislado)")
    parser.add_argument("sqlite_path", help="Ruta al archivo SQLite origen (copia de prueba)")
    parser.add_argument(
        "--output", "-o", default="scripts/d1_import.sql",
        help="Ruta del archivo SQL de salida (default: scripts/d1_import.sql)",
    )
    args = parser.parse_args()

    importer = D1Importer(args.sqlite_path, args.output)
    return importer.run()


if __name__ == "__main__":
    sys.exit(main())