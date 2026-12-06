"""Pruebas unitarias de seguridad Argon2, JWT y validación de configuración (RNF-03)."""

import pytest

from backend.core.config import Settings
from backend.core.enums import RolUsuario
from backend.core.exceptions import UnauthorizedError
from backend.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_y_verificacion_argon2() -> None:
    pwd_hash = hash_password("PizzaSegura123!")
    assert pwd_hash != "PizzaSegura123!"
    assert verify_password("PizzaSegura123!", pwd_hash) is True
    assert verify_password("ClaveIncorrecta", pwd_hash) is False


def test_emision_y_decodificacion_jwt_por_rol() -> None:
    token = create_access_token("usr-123", RolUsuario.CAJERO_MESERO)
    payload = decode_access_token(token)
    assert payload["sub"] == "usr-123"
    assert payload["rol"] == "CAJERO_MESERO"


def test_debe_rechazar_token_jwt_alterado() -> None:
    token = create_access_token("usr-123", RolUsuario.CLIENTE) + "x"
    with pytest.raises(UnauthorizedError):
        decode_access_token(token)


def test_settings_debe_rechazar_secreto_default_en_produccion() -> None:
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(app_env="production")
