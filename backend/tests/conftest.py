"""Configuración y fixtures compartidos para las pruebas de NEXUS-004.1.

Reglas:
- Usar una base de datos SQLite en memoria aislada (nunca `backend/nexus.db`).
- Cada prueba obtiene una sesión nueva y limpia con rollback al finalizar.
- Proveer un cliente HTTP asíncrono (httpx) sobre la app FastAPI.
- No ejecutar operaciones destructivas ni contra la base de desarrollo.
"""

from typing import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.config import get_settings
from app.main import create_app


# Motor de pruebas: SQLite en memoria, creado una sola vez al importar este módulo.
# Se usa en toda la sesión de pruebas. Nunca apunta a backend/nexus.db.
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True,
    poolclass=StaticPool,
    connect_args={"check_same_thread": False},
)


@pytest.fixture(scope="session", autouse=True)
def create_test_tables() -> None:
    """Crea todas las tablas en la base de pruebas en memoria (una vez por sesión)."""

    async def _create() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    import asyncio

    asyncio.get_event_loop().run_until_complete(_create())


@pytest.fixture()
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Sesión de base de datos aislada por prueba (rollback al finalizar)."""
    connection = await test_engine.connect()
    transaction = await connection.begin()
    session = AsyncSession(bind=connection, expire_on_commit=False)
    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()


@pytest.fixture()
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Cliente HTTP sobre la app con `get_db` sobrescrito por la sesión de prueba."""
    app = create_app()

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture()
def settings():
    """Configuración de la aplicación (lee .env, no modificada por las pruebas)."""
    return get_settings()
