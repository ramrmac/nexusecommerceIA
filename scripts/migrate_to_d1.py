#!/usr/bin/env python3
"""Migrar datos de SQLite local a Cloudflare D1."""

import asyncio
import sqlite3
import sys
import os

# Agregar path del proyecto
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cloudflare import D1Database

# Mapping de tablas SQLite -> D1 (algunas tablas pueden tener nombres diferentes)
TABLE_MAPPING = {
    "users": "users",
    "workspaces": "workspaces", 
    "user_workspace": "user_workspace",
    "api_keys": "api_keys",
    "transactions": "transactions",
    "webhook_events": "webhook_events",
    "reconciliations": "reconciliations",
    "agents": "agents",
    "agent_collaboration_edges": "agent_collaboration_edges",
    "workflows": "workflows",
    "workflow_nodes": "workflow_nodes",
    "workflow_edges": "workflow_edges",
    "workflow_executions": "workflow_executions",
    "conversations": "conversations",
    "messages": "messages",
    "contacts": "contacts",
    "chatbots": "chatbots",
    "approvals": "approvals",
    "products": "products",
    "affiliate_networks": "affiliate_networks",
    "market_niches": "market_niches",
    "leads": "leads",
    "campaigns": "campaigns",
    "landing_pages": "landing_pages",
    "funnels": "funnels",
}

async def migrate_table(cursor, d1: D1Database, table: str, pk: str = "id"):
    """Migrar una tabla completa de SQLite a D1."""
    d1_table = TABLE_MAPPING.get(table, table)
    
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    
    if not rows:
        print(f"  ⏭️  {table}: vacía, saltando")
        return 0
    
    columns = [desc[0] for desc in cursor.description]
    placeholders = ", ".join(["?" for _ in columns])
    cols_str = ", ".join(columns)
    
    # Verificar si la tabla existe en D1
    try:
        await d1.prepare(f"SELECT 1 FROM {d1_table} LIMIT 1").bind().run()
    except Exception:
        print(f"  ⚠️  Tabla {d1_table} no existe en D1, saltando")
        return 0
    
    batch_size = 50
    migrated = 0
    
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i+batch_size]
        for row in batch:
            values = tuple(row)
            try:
                await d1.prepare(
                    f"INSERT OR REPLACE INTO {d1_table} ({cols_str}) VALUES ({placeholders})"
                ).bind(*values).run()
                migrated += 1
            except Exception as e:
                print(f"  ❌ Error migrando fila {row[0] if row else 'unknown'} en {table}: {e}")
    
    print(f"  ✅ {table}: {migrated}/{len(rows)} filas migradas")
    return migrated

async def migrate_sqlite_to_d1(sqlite_path: str, d1: D1Database):
    """Migrar base de datos completa de SQLite a D1."""
    print(f"🔄 Iniciando migración desde {sqlite_path}...")
    
    # Conectar SQLite origen
    conn = sqlite3.connect(sqlite_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Obtener tablas existentes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE '_%' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall() if row[0] in TABLE_MAPPING]
    
    total_migrated = 0
    
    for table in tables:
        print(f"\n📋 Migrando tabla: {table}")
        try:
            migrated = await migrate_table(cursor, d1, table)
            total_migrated += migrated
        except Exception as e:
            print(f"  ❌ Error en tabla {table}: {e}")
    
    conn.close()
    print(f"\n✅ Migración completada: {total_migrated} filas totales migradas")

async def main():
    import argparse
    parser = argparse.ArgumentParser(description="Migrar SQLite a Cloudflare D1")
    parser.add_argument("sqlite_path", help="Ruta al archivo SQLite origen")
    parser.add_argument("--d1-binding", default="DB", help="Nombre del binding D1 (default: DB)")
    args = parser.parse_args()
    
    # Verificar que existe el archivo SQLite
    if not os.path.exists(args.sqlite_path):
        print(f"❌ Archivo SQLite no encontrado: {args.sqlite_path}")
        sys.exit(1)
    
    # En Workers, el binding se inyecta automáticamente
    # Para uso local, necesitamos mock o conexión real
    # Este script está diseñado para ejecutarse DENTRO de un Worker
    # via: wrangler d1 execute nexus-db --command ".read scripts/migrate_to_d1.py"
    
    print("⚠️  Este script está diseñado para ejecutarse dentro de Cloudflare Workers")
    print("   Usa: wrangler d1 execute nexus-db --remote --command='.read scripts/migrate_to_d1.py'")
    print("   O ejecuta desde el contexto de un Worker deployado")

if __name__ == "__main__":
    asyncio.run(main())