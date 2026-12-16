"""Pruebas de autenticación (lógica de servicio, sin necesidad de montar el router).

Verifica create_access_token y decode_token de app.services.auth.
El endpoint /api/v1/auth/login existe pero no está montado en router.py;
se montará en la Fase L junto con el resto de routers.
"""

from datetime import timedelta

import pytest

from app.services.auth import create_access_token, decode_token


class TestTokenService:
    async def test_create_and_decode_token(self):
        token = create_access_token(
            {"sub": "usuario@prueba.local"}, expires_delta=timedelta(minutes=30)
        )
        assert isinstance(token, str)
        assert len(token) > 0

        payload = decode_token(token)
        assert payload is not None
        assert payload.get("sub") == "usuario@prueba.local"
        assert "exp" in payload

    async def test_decode_invalid_token_returns_none(self):
        assert decode_token("token-invalido.abc.def") is None
        assert decode_token("") is None


class TestAuthEndpoints:
    async def test_register_then_login_then_me(self, client):
        email = "registro@prueba.com"
        password = "secreto123"

        # Registro
        reg = await client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "password": password,
                "full_name": "Usuario Registro",
                "workspace_slug": "ws-registro",
            },
        )
        assert reg.status_code == 201, reg.text
        reg_data = reg.json()
        assert reg_data["email"] == email
        assert reg_data["role"] == "admin"

        # Login con contraseña correcta
        log = await client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )
        assert log.status_code == 200, log.text
        token = log.json()["access_token"]
        assert token

        # Login con contraseña incorrecta debe fallar
        bad = await client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": "incorrecta"},
        )
        assert bad.status_code == 401

        # /me con token válido
        me_resp = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert me_resp.status_code == 200, me_resp.text
        assert me_resp.json()["email"] == email

        # /me sin token debe fallar (no hay fallback a demo)
        no_token = await client.get("/api/v1/auth/me")
        assert no_token.status_code == 401


class TestProductionSecretValidation:
    """La aplicación debe rechazar el arranque en producción con SECRET_KEY insegura."""

    def test_development_with_default_secret_is_accepted(self):
        from app.core.config import Settings

        settings = Settings(ENVIRONMENT="development")
        assert settings.SECRET_KEY == "dev-secret-key-change-in-production"

    def test_production_with_default_secret_is_rejected(self):
        from app.core.config import Settings

        try:
            Settings(ENVIRONMENT="production")
        except ValueError as exc:
            assert "SECRET_KEY" in str(exc)
            assert "producción" in str(exc).lower() or "production" in str(exc).lower()
            return
        raise AssertionError("Se esperaba ValueError por SECRET_KEY insegura en producción")

    def test_production_with_secure_secret_is_accepted(self):
        from app.core.config import Settings

        settings = Settings(
            ENVIRONMENT="production",
            SECRET_KEY="clave-segura-de-produccion-de-32-caracteres-minimo",
        )
        assert settings.ENVIRONMENT == "production"
        assert settings.SECRET_KEY != "dev-secret-key-change-in-production"

