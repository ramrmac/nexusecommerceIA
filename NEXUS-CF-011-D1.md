# NEXUS-CF-011-D1

> Integración de Cloudflare D1: binding, esquema, migraciones y capa de acceso a datos.

---

## 1. Binding D1 en wrangler.toml

```toml
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "<DATABASE_ID_REAL>"  # Usuario debe proporcionar
```

En `workers_entry.py`, el binding se inyecta como variable global `DB`:
```python
DB = None  # type: ignore  # Inyectado por Cloudflare Workers
app = create_app(d1_database=DB, ...)
```

En `main.py` lifespan:
```python
await init_db_d1(_d1_database)  # _d1_database = DB binding
```

---

## 2. Capa de Acceso a Datos: database_d1.py

**Arquitectura**: No usar SQLAlchemy engine async estándar. D1 expone API `prepare()`/`bind()`/`run()`/`all()`/`first()`.

`database_d1.py` implementa:
- `D1Dialect` → traduce SQLAlchemy Core → SQL crudo + params
- `D1AsyncEngine` → wrapper compatible con `AsyncEngine` interface
- `D1Connection` / `D1Transaction` → context managers para transacciones
- `D1SessionFactory` → `async_sessionmaker` que devuelve `AsyncSession`
- `_create_tables_d1()` → CREATE TABLE vía `db.exec(SQL)`

**Variables globales** (inicializadas en `init_db_d1`):
```python
D1SessionLocal = None  # D1SessionFactory(DB)
D1Engine = None        # D1AsyncEngine(DB)
D1_DB = None           # DB binding directo
```

**Dependency para FastAPI**:
```python
async def get_db_d1() -> AsyncGenerator[AsyncSession, None]:
    async with D1SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

---

## 3. Incompatibilidad Crítica: Modelos SQLAlchemy vs D1

### Problema: `PG_UUID` en modelos

`backend/app/models/base.py`:
```python
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),  # ❌ PostgreSQL-specific
        primary_key=True,
        default=uuid.uuid4,
    )
```

**D1 es SQLite-compatible**: UUIDs se almacenan como `BLOB` (16 bytes) o `TEXT` (hex).

### Solución: Dual-mode Base Model

Crear `backend/app/models/base_d1.py` con UUID como `LargeBinary` (BLOB):

```python
# backend/app/models/base_d1.py
import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import DateTime, LargeBinary, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

class UUIDMixin:
    """UUID almacenado como BLOB (16 bytes) para D1/SQLite."""
    id: Mapped[bytes] = mapped_column(
        LargeBinary(16),
        primary_key=True,
        default=lambda: uuid.uuid4().bytes,
        nullable=False,
    )

    @property
    def id_hex(self) -> str:
        """UUID como string hex para APIs/responses."""
        if isinstance(self.id, bytes):
            return self.id.hex()
        return str(self.id)

    @classmethod
    def from_hex(cls, hex_str: str) -> bytes:
        return bytes.fromhex(hex_str)

class BaseModel(Base, UUIDMixin, TimestampMixin):
    __abstract__ = True

class SoftDeleteMixin:
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    is_deleted: Mapped[bool] = mapped_column(default=False, nullable=False)
```

**Migración de modelos**: Cada modelo debe heredar de `BaseModel` (D1 version) en lugar de `BaseModel` (PostgreSQL version). Mantener ambos archivos y usar el adecuado según entorno.

---

## 4. Esquema D1: scripts/d1_schema.sql

Ya existe y es completo. Tablas principales:

| Tabla | PK | FKs | Índices Clave |
|-------|----|-----|---------------|
| `users` | id (BLOB) | - | email (UNIQUE) |
| `workspaces` | id (BLOB) | owner_id → users | slug (UNIQUE), owner_id |
| `user_workspace` | (user_id, workspace_id) | user_id → users, workspace_id → workspaces | - |
| `api_keys` | id (BLOB) | user_id, workspace_id | key_hash (UNIQUE), workspace_id |
| `transactions` | id (BLOB) | workspace_id, reconciliation_id | workspace_id+status, workspace_id+origin, reference+provider, provider_* |
| `campaigns` | id (BLOB) | workspace_id | workspace_id |
| `leads` | id (BLOB) | workspace_id, assigned_to | workspace_id |
| `landing_pages` | id (BLOB) | campaign_id, workspace_id | slug (UNIQUE) |
| `funnels` | id (BLOB) | campaign_id, workspace_id | workspace_id |
| `approvals` | id (BLOB) | requester_id, approver_id, workspace_id | workspace_id |
| `webhook_events` | id (BLOB) | - | - |
| `reconciliations` | id (BLOB) | - | - |

**Tipos de datos D1**:
- UUID → `BLOB PRIMARY KEY` (16 bytes)
- Fechas → `TEXT` (ISO 8601)
- Boolean → `INTEGER` (0/1)
- JSON → `TEXT` (serializado)
- Enum/Status → `TEXT`

---

## 5. Migraciones SQL Versionadas (Reemplazo de Alembic)

Como Alembic no funciona contra binding D1, usar migraciones SQL numeradas:

```
scripts/migrations/
├── 0001_initial_schema.sql
├── 0002_add_transaction_indexes.sql
├── 0003_add_approval_fields.sql
└── ...
```

**Aplicar en D1**:
```bash
wrangler d1 execute nexus-db --remote --file=scripts/migrations/0001_initial_schema.sql
wrangler d1 execute nexus-db --remote --file=scripts/migrations/0002_add_transaction_indexes.sql
```

**Tracking de versión**: Tabla `__d1_migrations` en D1:
```sql
CREATE TABLE IF NOT EXISTS __d1_migrations (
    version INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

Script aplicador (Python, para CI/CD):
```python
# scripts/apply_migrations.py
import subprocess
import sys

MIGRATIONS_DIR = "scripts/migrations"

def get_applied_versions(db_name: str) -> set:
    result = subprocess.run(
        ["wrangler", "d1", "execute", db_name, "--remote", "--command",
         "SELECT version FROM __d1_migrations"],
        capture_output=True, text=True
    )
    # Parse output...
    return set()

def apply_migration(db_name: str, filepath: str, version: int, name: str):
    subprocess.run(
        ["wrangler", "d1", "execute", db_name, "--remote", "--file", filepath],
        check=True
    )
    subprocess.run(
        ["wrangler", "d1", "execute", db_name, "--remote", "--command",
         f"INSERT INTO __d1_migrations (version, name) VALUES ({version}, '{name}')"],
        check=True
    )
```

---

## 6. Validación de Esquema vs Modelos

| Modelo SQLAlchemy | Tabla D1 | Compatible | Acción |
|-------------------|----------|------------|--------|
| User (PG_UUID) | users (BLOB) | ❌ | Usar BaseModel D1 |
| Workspace (PG_UUID) | workspaces (BLOB) | ❌ | Usar BaseModel D1 |
| Transaction (PG_UUID) | transactions (BLOB) | ❌ | Usar BaseModel D1 |
| Campaign (PG_UUID) | campaigns (BLOB) | ❌ | Usar BaseModel D1 |
| Lead (PG_UUID) | leads (BLOB) | ❌ | Usar BaseModel D1 |
| ... | ... | ❌ | Todos requieren BaseModel D1 |

**Estrategia**: Mantener modelos actuales para desarrollo local (SQLite/PostgreSQL). Para Workers, usar modelos D1-compatibles o adaptar el dialecto D1 para mapear `PG_UUID` → `BLOB` automáticamente.

---

## 7. Adaptación del Dialecto D1 para UUIDs

En `database_d1.py`, `D1Connection.execute()` compila cláusulas SQLAlchemy:

```python
async def execute(self, clause, *args, **kwargs):
    compiler = clause.compile(dialect=SQLiteDialect(), compile_kwargs={"literal_binds": False})
    sql = str(compiler)
    params = tuple(compiler.params.values()) if compiler.params else ()
    return await self.dialect.execute(sql, params)
```

**Problema**: `PG_UUID` compila a `UUID` type que SQLite no conoce.

**Fix**: Registrar compilador custom para `PG_UUID` en dialecto SQLite:

```python
from sqlalchemy.dialects.sqlite import SQLiteDialect
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy import types

@SQLiteDialect.visit_PG_UUID
def visit_PG_UUID(self, type_, **kw):
    return self.visit_BLOB(type_, **kw)

# O más simple: en compiler params, convertir uuid.UUID → bytes
```

---

## 8. Consultas Críticas a Validar en D1

| Endpoint | Consulta | Validación |
|----------|----------|------------|
| `POST /auth/login` | `SELECT * FROM users WHERE email = ?` | Índice email, password verify |
| `GET /auth/me` | `SELECT * FROM users WHERE id = ?` | PK lookup |
| `GET /sales/leads` | `SELECT * FROM leads WHERE workspace_id = ?` | Índice workspace_id |
| `GET /analytics/dashboard` | Agregaciones COUNT/SUM por workspace | GROUP BY performance |
| `POST /payments/webhooks/pey` | UPSERT transaction por reference | UNIQUE reference |
| `GET /workflows` | JOIN workflows + nodes + edges | Múltiples FKs |

---

## 9. Transacciones en D1

D1 soporta transacciones vía `db.batch([stmt1, stmt2, ...])` (atómico).

En `database_d1.py`, `D1Transaction` usa `D1Connection` que no implementa batch real.

**Fix requerido**: Implementar `D1Transaction` usando `db.batch()`:

```python
class D1Transaction:
    def __init__(self, db: "D1Database"):
        self.db = db
        self.statements = []
    
    def add(self, query: str, params: tuple = ()):
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        self.statements.append(stmt)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            return False
        await self.db.batch(self.statements)
        return True
```

---

## 10. Resumen de Acciones Requeridas

| Acción | Prioridad |
|--------|-----------|
| Crear `base_d1.py` con `LargeBinary` UUID | 🔴 Crítica |
| Actualizar modelos para usar `base_d1.BaseModel` en Workers | 🔴 Crítica |
| Fix `D1Transaction` para usar `db.batch()` | 🔴 Crítica |
| Crear `scripts/migrations/0001_initial_schema.sql` desde `d1_schema.sql` | 🟡 Alta |
| Implementar aplicador de migraciones versionado | 🟡 Alta |
| Validar dialecto D1 compila `PG_UUID` → `BLOB` | 🟡 Alta |
| Probar `init_db_d1` crea tablas correctamente en D1 real | 🟡 Alta |
| Verificar `get_db_d1` dependency inyecta sesión funcional | 🟡 Alta |