"""Utilidades de hashing Argon2, emisión/validación JWT y dependencias RBAC."""

from datetime import timedelta
from typing import Annotated

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.core.database import get_db, utc_now
from backend.core.enums import RolUsuario
from backend.core.exceptions import ForbiddenError, UnauthorizedError

_hasher = PasswordHasher()
_bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(plain_password: str) -> str:
    """Genera hash Argon2 seguro a partir de la contraseña en texto plano."""
    return _hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verifica de forma segura una contraseña contra su hash Argon2."""
    try:
        return _hasher.verify(password_hash, plain_password)
    except VerifyMismatchError:
        return False


def create_access_token(user_id: str, rol: RolUsuario) -> str:
    """Emite un token JWT firmado con expiración configurada."""
    settings = get_settings()
    now = utc_now()
    payload = {
        "sub": user_id,
        "rol": rol.value,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_expire_minutes)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, str]:
    """Decodifica y valida un JWT; lanza UnauthorizedError si es inválido o expiró."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except InvalidTokenError as exc:
        raise UnauthorizedError("Token de sesión inválido o expirado.") from exc

    if not payload.get("sub") or not payload.get("rol"):
        raise UnauthorizedError("Token de sesión incompleto.")
    return payload


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
):
    """Resuelve el usuario autenticado activo desde el encabezado Bearer."""
    from backend.modules.auth.models import Usuario

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Se requiere autenticación Bearer.")

    payload = decode_access_token(credentials.credentials)
    user = db.get(Usuario, payload["sub"])
    if user is None or not user.activo:
        raise UnauthorizedError("Usuario no encontrado o inactivo.")
    return user


def require_roles(*allowed_roles: RolUsuario):
    """Dependencia RBAC reutilizable para restringir endpoints por rol."""

    def _checker(current_user: Annotated[object, Depends(get_current_user)]):
        if current_user.rol not in allowed_roles:
            raise ForbiddenError("Tu rol no tiene permisos para ejecutar esta operación.")
        return current_user

    return _checker
