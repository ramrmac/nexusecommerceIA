#!/usr/bin/env python3
"""Aplicador de migraciones SQL versionadas para Cloudflare D1.

Uso:
    python scripts/apply_migrations.py nexus-db-test
    python scripts/apply_migrations.py nexus-db --dry-run
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


MIGRATIONS_DIR = Path("scripts/migrations")


def get_applied_versions(db_name: str) -> set[int]:
    """Obtener versiones ya aplicadas desde D1."""
    try:
        result = subprocess.run(
            [
                "wrangler", "d1", "execute", db_name, "--remote",
                "--command", "SELECT version FROM __d1_migrations ORDER BY version"
            ],
            capture_output=True, text=True, check=False
        )
        if result.returncode != 0:
            # Tabla no existe o error
            return set()
        
        # Parsear salida: buscar números en líneas
        versions = set()
        for line in result.stdout.splitlines():
            match = re.search(r'\b(\d+)\b', line)
            if match:
                versions.add(int(match.group(1)))
        return versions
    except Exception as e:
        print(f"⚠️  Error consultando migraciones aplicadas: {e}")
        return set()


def get_migration_files() -> list[tuple[int, str, Path]]:
    """Obtener archivos de migración ordenados por versión."""
    migrations = []
    for file in sorted(MIGRATIONS_DIR.glob("*.sql")):
        match = re.match(r'^(\d{4})_(.+)\.sql$', file.name)
        if match:
            version = int(match.group(1))
            name = match.group(2)
            migrations.append((version, name, file))
    return migrations


def apply_migration(db_name: str, filepath: Path, version: int, name: str, dry_run: bool = False) -> bool:
    """Aplicar una migración individual."""
    print(f"  -> Aplicando v{version}: {name}")
    
    if dry_run:
        print(f"     [DRY-RUN] wrangler d1 execute {db_name} --remote --file {filepath}")
        return True
    
    try:
        # Ejecutar archivo SQL
        result = subprocess.run(
            ["wrangler", "d1", "execute", db_name, "--remote", "--file", str(filepath)],
            capture_output=True, text=True, check=True
        )
        print(f"     [OK] SQL ejecutado")
        
        # Registrar en tabla de migraciones
        result = subprocess.run(
            [
                "wrangler", "d1", "execute", db_name, "--remote",
                "--command", f"INSERT INTO __d1_migrations (version, name) VALUES ({version}, '{name}')"
            ],
            capture_output=True, text=True, check=True
        )
        print(f"     [OK] Registrado en __d1_migrations")
        return True
    except subprocess.CalledProcessError as e:
        print(f"     ❌ Error: {e.stderr}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Aplicar migraciones SQL a D1")
    parser.add_argument("database", help="Nombre de la base de datos D1 (ej: nexus-db-test)")
    parser.add_argument("--dry-run", action="store_true", help="Solo mostrar qué se ejecutaría")
    parser.add_argument("--force", action="store_true", help="Forzar reaplicación (ignora versiones ya aplicadas)")
    args = parser.parse_args()

    db_name = args.database
    dry_run = args.dry_run
    force = args.force

    print(f"[SYNC] Aplicando migraciones a D1: {db_name}")
    if dry_run:
        print("   (DRY-RUN - no se ejecutará nada)")

    # Obtener migraciones disponibles
    migrations = get_migration_files()
    if not migrations:
        print("❌ No se encontraron archivos de migración en scripts/migrations/")
        return 1

    print(f"[LIST] Migraciones disponibles: {len(migrations)}")
    for v, n, _ in migrations:
        print(f"   v{v}: {n}")

    # Obtener ya aplicadas
    applied = get_applied_versions(db_name)
    if applied:
        print(f"[OK] Ya aplicadas: {sorted(applied)}")
    else:
        print("[EMPTY] No hay migraciones aplicadas previamente")

    # Determinar pendientes
    pending = [(v, n, f) for v, n, f in migrations if force or v not in applied]
    
    if not pending:
        print("[DONE] Todas las migraciones ya están aplicadas")
        return 0

    print(f"\n[PENDING] Pendientes: {len(pending)}")
    
    success = 0
    failed = 0
    for version, name, filepath in pending:
        if apply_migration(db_name, filepath, version, name, dry_run):
            success += 1
        else:
            failed += 1
            if not dry_run:
                print(f"❌ Falló migración v{version}, deteniendo")
                break

    print(f"\n[STATS] Resultado: {success} exitosas, {failed} fallidas")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())