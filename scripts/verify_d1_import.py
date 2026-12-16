#!/usr/bin/env python3
"""Verificación de integridad: compara SQLite (origen) vs D1 (destino).

Prototipo aislado: lee ambos lados y genera un informe de comparación.
No modifica nada. No toca producción.

Uso:
    python scripts/verify_d1_import.py backend/nexus_test.db d1_row_counts.json --output scripts/verification_report.txt

d1_row_counts.json es un archivo que tú generas manualmente consultando D1:
    wrangler d1 execute nexus-db-test --remote --command="SELECT 'users', COUNT(*) FROM users UNION ALL SELECT 'workspaces', COUNT(*) FROM workspaces; ..."

O también puedes pasarlo como salida de un script que consulte D1 vía API.
"""

import argparse
import json
import os
import sqlite3
import sys
from typing import Any, Dict, List

TABLES: List[str] = [
    "users", "workspaces", "user_workspace", "api_keys",
    "campaigns", "leads", "transactions", "offers", "products",
    "affiliate_networks", "market_niches", "landing_pages", "funnels",
    "approvals", "workflows", "workflow_nodes", "workflow_edges",
    "workflow_executions", "conversations", "messages", "contacts",
    "chatbots", "agents", "agent_collaboration_edges",
    "webhook_events", "reconciliations",
]


def read_sqlite_counts(sqlite_path: str) -> Dict[str, int]:
    """Lee conteos de filas por tabla desde SQLite."""
    counts: Dict[str, int] = {}
    if not os.path.exists(sqlite_path):
        return counts
    conn = sqlite3.connect(sqlite_path)
    try:
        cur = conn.cursor()
        for table in TABLES:
            try:
                cur.execute(f'SELECT COUNT(*) FROM "{table}"')
                counts[table] = cur.fetchone()[0]
            except sqlite3.OperationalError:
                counts[table] = -1  # tabla no existe
    finally:
        conn.close()
    return counts


def load_d1_counts(path: str) -> Dict[str, int]:
    """Carga conteos de D1 desde un JSON generado por el usuario."""
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        return {str(k): int(v) for k, v in data.items()}
    return {}


def generate_report(
    sqlite_counts: Dict[str, int],
    d1_counts: Dict[str, int],
) -> str:
    lines: List[str] = [
        "=== INFORME DE VERIFICACIÓN DE INTEGRIDAD (SQLite vs D1) ===",
        f"{'Tabla':30s} {'SQLite':>8s} {'D1':>8s} {'Estado':>10s}",
        "-" * 60,
    ]
    all_match = True
    for table in TABLES:
        s = sqlite_counts.get(table, -1)
        d = d1_counts.get(table, -1)
        if s == -1 and d == -1:
            estado = "N/A"
        elif s == d:
            estado = "OK"
        else:
            estado = "DIFERENCIA"
            all_match = False
        lines.append(f"{table:30s} {s:8d} {d:8d} {estado:>10s}")
    lines.append("-" * 60)
    lines.append(f"Resultado: {'TODAS LAS TABLAS COINCIDEN' if all_match else 'HAY DIFERENCIAS - REVISAR'}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Verificar integridad SQLite vs D1")
    parser.add_argument("sqlite_path", help="Ruta al archivo SQLite origen (copia de prueba)")
    parser.add_argument("d1_counts_json", help="JSON con conteos de D1 (generado por el usuario)")
    parser.add_argument(
        "--output", "-o", default="scripts/verification_report.txt",
        help="Ruta del informe de salida",
    )
    args = parser.parse_args()

    sqlite_counts = read_sqlite_counts(args.sqlite_path)
    d1_counts = load_d1_counts(args.d1_counts_json)

    report = generate_report(sqlite_counts, d1_counts)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(report)

    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())