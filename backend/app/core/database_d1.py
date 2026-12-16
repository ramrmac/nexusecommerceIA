"""Driver D1 personalizado para SQLAlchemy en Cloudflare Workers.

Versión corregida para NEXUS-CF-011:
- UUID handling nativo (BLOB 16 bytes)
- Transacciones reales via db.batch()
- Dialecto compatible con SQLAlchemy Core
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any, List, Tuple, Optional, Dict, TYPE_CHECKING
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text, Column, String, MetaData, Table, inspect
from sqlalchemy.dialects.sqlite.pysqlite import SQLiteDialect
from sqlalchemy.sql.compiler import SQLCompiler
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy import event
from sqlalchemy.sql import ClauseElement
import json

# Definir Base y UUIDType aquí para evitar import circular
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """Base class for all models (D1 compatible)."""
    pass

from app.models.base_d1 import UUIDType

# Import condicional para cloudflare (solo disponible en Workers)
if TYPE_CHECKING:
    from cloudflare import D1Database
else:
    try:
        from cloudflare import D1Database
    except ImportError:
        D1Database = None  # type: ignore


class D1Dialect:
    """Dialecto D1 mínimo para SQLAlchemy Core."""
    name = "d1"
    driver = "d1"
    
    def __init__(self, db: "D1Database"):
        self.db = db
    
    async def execute(self, query: str, params: Tuple = ()) -> Any:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        return await stmt.run()
    
    async def fetchall(self, query: str, params: Tuple = ()) -> List[dict]:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        result = await stmt.all()
        return [dict(row) for row in result.results] if result.results else []
    
    async def fetchone(self, query: str, params: Tuple = ()) -> Optional[dict]:
        stmt = self.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        result = await stmt.first()
        return dict(result) if result else None

    async def batch(self, statements: List[Any]) -> List[Any]:
        """Ejecutar múltiples statements en transacción atómica."""
        return await self.db.batch(statements)


class D1AsyncEngine:
    """Wrapper async engine compatible con SQLAlchemy."""
    
    def __init__(self, db: "D1Database"):
        self.dialect = D1Dialect(db)
        self.db = db
        self._pool = NullPool()
    
    async def connect(self):
        return D1Connection(self.dialect)
    
    def begin(self):
        return D1Transaction(self.dialect)

    @property
    def pool(self):
        return self._pool


class D1Connection:
    """Conexión que traduce SQLAlchemy Core → D1 API."""
    
    def __init__(self, dialect: D1Dialect):
        self.dialect = dialect
        self._transaction: Optional[D1Transaction] = None
    
    def _compile_clause(self, clause) -> Tuple[str, Tuple]:
        """Compilar cláusula SQLAlchemy a SQL + params."""
        if isinstance(clause, str):
            return clause, ()
        
        compiler = clause.compile(
            dialect=SQLiteDialect(), 
            compile_kwargs={"literal_binds": False}
        )
        sql = str(compiler)
        params = tuple(compiler.params.values()) if compiler.params else ()
        return sql, params
    
    async def execute(self, clause, *args, **kwargs):
        sql, params = self._compile_clause(clause)
        
        # Convertir params UUID/bytes si es necesario
        processed_params = []
        for p in params:
            if hasattr(p, 'bytes'):  # uuid.UUID
                processed_params.append(p.bytes)
            elif hasattr(p, 'hex'):  # bytes
                processed_params.append(p)
            else:
                processed_params.append(p)
        
        return await self.dialect.execute(sql, tuple(processed_params))
    
    async def scalar(self, clause, *args, **kwargs):
        sql, params = self._compile_clause(clause)
        result = await self.dialect.fetchone(sql, params)
        if result:
            return list(result.values())[0]
        return None
    
    async def fetchall(self, clause, *args, **kwargs):
        sql, params = self._compile_clause(clause)
        return await self.dialect.fetchall(sql, params)
    
    async def fetchone(self, clause, *args, **kwargs):
        sql, params = self._compile_clause(clause)
        return await self.dialect.fetchone(sql, params)
    
    async def commit(self):
        if self._transaction:
            await self._transaction.commit()
            self._transaction = None
    
    async def rollback(self):
        if self._transaction:
            await self._transaction.rollback()
            self._transaction = None
    
    async def close(self):
        pass


class D1Transaction:
    """Transacción real usando D1 batch() atómico."""
    
    def __init__(self, dialect: D1Dialect):
        self.dialect = dialect
        self.statements: List[Any] = []
        self._committed = False
    
    def add_statement(self, query: str, params: Tuple = ()):
        """Añadir statement a la transacción."""
        stmt = self.dialect.db.prepare(query)
        if params:
            stmt = stmt.bind(*params)
        self.statements.append(stmt)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
            return False
        await self.commit()
        return True
    
    async def commit(self):
        if self._committed:
            return
        if self.statements:
            await self.dialect.batch(self.statements)
        self._committed = True
    
    async def rollback(self):
        # D1 batch es atómico; si falla, no se aplica nada
        self.statements.clear()
        self._committed = True


# Session factory compatible con SQLAlchemy
class D1SessionFactory:
    def __init__(self, db: "D1Database"):
        self.engine = D1AsyncEngine(db)
        self._session_maker = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    
    async def __call__(self) -> AsyncSession:
        return self._session_maker()


# Variables globales (se inyectan en lifespan)
D1SessionLocal = None
D1Engine = None
D1_DB = None

async def init_db_d1(db: "D1Database"):
    """Inicializar conexión D1 y crear tablas."""
    global D1SessionLocal, D1Engine, D1_DB
    D1_DB = db
    D1Engine = D1AsyncEngine(db)
    D1SessionLocal = D1SessionFactory(db)
    
    # Crear tablas via SQL directo
    await _create_tables_d1(db)

async def close_db_d1():
    pass  # D1 no requiere close explícito


async def get_db_d1() -> AsyncGenerator[AsyncSession, None]:
    """Dependency para FastAPI."""
    global D1SessionLocal
    if D1SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db_d1() first.")
    async with D1SessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def _create_tables_d1(db: "D1Database"):
    """Crear esquema completo en D1 (idempotente)."""
    
    # ============================================
    # USUARIOS Y AUTENTICACIÓN
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS users (
            id BLOB PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            avatar_url TEXT,
            role TEXT DEFAULT 'operator',
            status TEXT DEFAULT 'active',
            permissions TEXT DEFAULT '[]',
            last_login TEXT,
            email_verified INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            deleted_at TEXT,
            is_deleted INTEGER DEFAULT 0
        )
    """)
    await db.exec("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_users_workspace ON users(created_at)")
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS workspaces (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            description TEXT,
            logo_url TEXT,
            settings TEXT DEFAULT '{}',
            is_active INTEGER DEFAULT 1,
            owner_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)
    await db.exec("CREATE INDEX IF NOT EXISTS idx_workspaces_slug ON workspaces(slug)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_workspaces_owner ON workspaces(owner_id)")
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS user_workspace (
            user_id BLOB NOT NULL,
            workspace_id BLOB NOT NULL,
            PRIMARY KEY (user_id, workspace_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS api_keys (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            key_hash TEXT UNIQUE NOT NULL,
            key_prefix TEXT NOT NULL,
            scopes TEXT DEFAULT '[]',
            expires_at TEXT,
            last_used_at TEXT,
            is_active INTEGER DEFAULT 1,
            user_id BLOB NOT NULL,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    await db.exec("CREATE INDEX IF NOT EXISTS idx_api_keys_workspace ON api_keys(workspace_id)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_api_keys_key_hash ON api_keys(key_hash)")
    
    # ============================================
    # PAGOS Y TRANSACCIONES
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS transactions (
            id BLOB PRIMARY KEY,
            reference TEXT UNIQUE NOT NULL,
            external_id TEXT,
            amount REAL NOT NULL,
            currency TEXT DEFAULT 'MXN',
            net_amount REAL,
            fee_amount REAL,
            fee_percentage REAL,
            origin TEXT DEFAULT 'direct_sale',
            provider TEXT DEFAULT 'pey',
            status TEXT DEFAULT 'pending',
            payment_method TEXT,
            qr_code_url TEXT,
            qr_code_data TEXT,
            payment_url TEXT,
            expires_at TEXT,
            customer_email TEXT,
            customer_phone TEXT,
            customer_name TEXT,
            merchant_account TEXT,
            merchant_name TEXT,
            affiliate_network TEXT,
            affiliate_product_id TEXT,
            tracking_id TEXT,
            subid TEXT,
            confirmed_at TEXT,
            failed_at TEXT,
            failure_reason TEXT,
            refunded_at TEXT,
            refund_reason TEXT,
            idempotency_key TEXT UNIQUE,
            reconciliation_status TEXT DEFAULT 'pending',
            reconciliation_id BLOB,
            provider_response TEXT DEFAULT '{}',
            provider_metadata TEXT DEFAULT '{}',
            provider_transaction_id TEXT,
            provider_payment_link_id TEXT,
            provider_codi_id TEXT,
            client_reference_id TEXT,
            is_simulated INTEGER DEFAULT 0,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id),
            FOREIGN KEY (reconciliation_id) REFERENCES reconciliations(id)
        )
    """)
    
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_workspace_status ON transactions(workspace_id, status)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_workspace_origin ON transactions(workspace_id, origin)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_reference_provider ON transactions(reference, provider)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_provider_transaction_id ON transactions(provider_transaction_id)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_provider_payment_link_id ON transactions(provider_payment_link_id)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_provider_codi_id ON transactions(provider_codi_id)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_client_reference_id ON transactions(client_reference_id)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_workspace_created ON transactions(workspace_id, created_at)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status)")
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS webhook_events (
            id BLOB PRIMARY KEY,
            event_id TEXT UNIQUE NOT NULL,
            event_type TEXT NOT NULL,
            provider TEXT DEFAULT 'pey',
            payload TEXT DEFAULT '{}',
            headers TEXT DEFAULT '{}',
            signature TEXT,
            signature_valid INTEGER,
            timestamp_valid INTEGER,
            status TEXT DEFAULT 'received',
            error_message TEXT,
            retry_count INTEGER DEFAULT 0,
            max_retries INTEGER DEFAULT 3,
            transaction_id BLOB,
            workspace_id BLOB NOT NULL,
            received_at TEXT NOT NULL,
            processed_at TEXT,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
            FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE SET NULL
        )
    """)
    await db.exec("CREATE INDEX IF NOT EXISTS idx_webhook_events_workspace_status ON webhook_events(workspace_id, status)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_webhook_events_provider_type ON webhook_events(provider, event_type)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_webhook_events_received_at ON webhook_events(received_at)")
    await db.exec("CREATE INDEX IF NOT EXISTS idx_webhook_events_event_id ON webhook_events(event_id)")
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS reconciliations (
            id BLOB PRIMARY KEY,
            internal_transaction_id BLOB,
            external_transaction_id TEXT,
            internal_amount REAL NOT NULL,
            external_amount REAL NOT NULL,
            difference REAL DEFAULT 0.0,
            status TEXT DEFAULT 'pending',
            match_type TEXT NOT NULL,
            confidence REAL DEFAULT 0.0,
            resolved_at TEXT,
            resolved_by BLOB,
            resolution_notes TEXT,
            provider TEXT DEFAULT 'pey',
            provider_batch_id TEXT,
            provider_settlement_date TEXT,
            meta TEXT DEFAULT '{}',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
            FOREIGN KEY (internal_transaction_id) REFERENCES transactions(id) ON DELETE SET NULL
        )
    """)
    
    # ============================================
    # AGENTES Y WORKFLOWS
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS agents (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            type TEXT NOT NULL,
            config TEXT DEFAULT '{}',
            status TEXT DEFAULT 'active',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS agent_collaboration_edges (
            id BLOB PRIMARY KEY,
            source_agent_id BLOB NOT NULL,
            target_agent_id BLOB NOT NULL,
            relationship_type TEXT NOT NULL,
            config TEXT DEFAULT '{}',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (source_agent_id) REFERENCES agents(id) ON DELETE CASCADE,
            FOREIGN KEY (target_agent_id) REFERENCES agents(id) ON DELETE CASCADE,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS workflows (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            definition TEXT DEFAULT '{}',
            status TEXT DEFAULT 'draft',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS workflow_nodes (
            id BLOB PRIMARY KEY,
            workflow_id BLOB NOT NULL,
            node_type TEXT NOT NULL,
            config TEXT DEFAULT '{}',
            position_x REAL DEFAULT 0,
            position_y REAL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS workflow_edges (
            id BLOB PRIMARY KEY,
            workflow_id BLOB NOT NULL,
            source_node_id BLOB NOT NULL,
            target_node_id BLOB NOT NULL,
            config TEXT DEFAULT '{}',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE,
            FOREIGN KEY (source_node_id) REFERENCES workflow_nodes(id) ON DELETE CASCADE,
            FOREIGN KEY (target_node_id) REFERENCES workflow_nodes(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS workflow_executions (
            id BLOB PRIMARY KEY,
            workflow_id BLOB NOT NULL,
            status TEXT DEFAULT 'pending',
            input_data TEXT DEFAULT '{}',
            output_data TEXT,
            error_message TEXT,
            started_at TEXT,
            completed_at TEXT,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    # ============================================
    # CONVERSACIONES Y MENSAJES
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS conversations (
            id BLOB PRIMARY KEY,
            channel TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            contact_id BLOB,
            assignee_id BLOB,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS messages (
            id BLOB PRIMARY KEY,
            conversation_id BLOB NOT NULL,
            content TEXT NOT NULL,
            direction TEXT NOT NULL,
            message_type TEXT DEFAULT 'text',
            metadata TEXT DEFAULT '{}',
            sender_id BLOB,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    # ============================================
    # CONTACTOS, CHATBOTS, LEADS, CAMPAÑAS
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS contacts (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            company TEXT,
            tags TEXT DEFAULT '[]',
            metadata TEXT DEFAULT '{}',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS chatbots (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            config TEXT DEFAULT '{}',
            status TEXT DEFAULT 'active',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS leads (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            company TEXT,
            status TEXT DEFAULT 'new',
            source TEXT,
            assigned_to BLOB,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'draft',
            start_date TEXT,
            end_date TEXT,
            budget REAL,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS landing_pages (
            id BLOB PRIMARY KEY,
            campaign_id BLOB,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            content TEXT DEFAULT '{}',
            status TEXT DEFAULT 'draft',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS funnels (
            id BLOB PRIMARY KEY,
            campaign_id BLOB,
            name TEXT NOT NULL,
            steps TEXT DEFAULT '[]',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    # ============================================
    # APROBACIONES, MARKET, PRODUCTOS, OFERTAS
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS approvals (
            id BLOB PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            requester_id BLOB NOT NULL,
            approver_id BLOB,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
            FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (approver_id) REFERENCES users(id) ON DELETE SET NULL
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS market_niches (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            score REAL,
            competition TEXT,
            trend TEXT,
            metadata TEXT DEFAULT '{}',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS products (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            price REAL,
            currency TEXT DEFAULT 'MXN',
            affiliate_url TEXT,
            affiliate_network TEXT,
            metadata TEXT DEFAULT '{}',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS offers (
            id BLOB PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            config TEXT DEFAULT '{}',
            status TEXT DEFAULT 'draft',
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    # ============================================
    # AUDITORÍA Y RESEARCH
    # ============================================
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id BLOB PRIMARY KEY,
            action TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id BLOB,
            user_id BLOB,
            workspace_id BLOB NOT NULL,
            changes TEXT DEFAULT '{}',
            ip_address TEXT,
            user_agent TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    await db.exec("""
        CREATE TABLE IF NOT EXISTS research_tasks (
            id BLOB PRIMARY KEY,
            query TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            result TEXT,
            workspace_id BLOB NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
        )
    """)
    
    print("✅ Todas las tablas creadas/verificadas en D1")