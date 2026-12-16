"""Pruebas de persistencia y esquema de la base de datos de pruebas.

Verifica que las tablas definidas en los modelos se crean correctamente
en la base de aislamiento (SQLite en memoria) y que se puede escribir y
leer un usuario sin tocar `backend/nexus.db`.
"""

from sqlalchemy import select

from app.models.user import User, UserRole, UserStatus


class TestDatabaseIsolation:
    async def test_users_table_exists_and_can_insert(self, db_session):
        user = User(
            email="usu@prueba.local",
            hashed_password="hash-falso",
            full_name="Usuario Prueba",
            role=UserRole.OPERATOR,
            status=UserStatus.ACTIVE,
            email_verified=False,
        )
        db_session.add(user)
        await db_session.commit()

        result = await db_session.execute(
            select(User).where(User.email == "usu@prueba.local")
        )
        found = result.scalar_one_or_none()
        assert found is not None
        assert found.full_name == "Usuario Prueba"
        assert found.role == UserRole.OPERATOR
        assert found.status == UserStatus.ACTIVE

    async def test_workspace_table_exists(self, db_session):
        from app.models.user import Workspace

        # owner_id es FK no nullable a users; creamos usuario primero.
        user = User(
            email="dueno@prueba.local",
            hashed_password="hash-falso",
            full_name="Dueño Prueba",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
        )
        db_session.add(user)
        await db_session.flush()

        ws = Workspace(
            name="Workspace de prueba",
            slug="ws-prueba",
            owner_id=user.id,
        )
        db_session.add(ws)
        await db_session.commit()

        assert ws.id is not None
        assert ws.slug == "ws-prueba"
        assert ws.is_active is True
