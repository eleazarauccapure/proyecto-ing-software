"""Lógica de negocio de registro, login y gestión de cuentas por rol."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.enums import RolUsuario
from backend.core.exceptions import ConflictError, UnauthorizedError, ValidationAppError
from backend.core.security import create_access_token, hash_password, verify_password
from backend.modules.auth.models import Usuario
from backend.modules.auth.schemas import (
    AuthTokenResponse,
    CrearUsuarioInternoRequest,
    LoginRequest,
    RegistroClienteRequest,
    UsuarioResponse,
)


def _normalizar_email(email: str) -> str:
    return email.strip().lower()


def registrar_cliente(db: Session, payload: RegistroClienteRequest) -> AuthTokenResponse:
    """Registra un usuario con rol CLIENTE y emite su token JWT inicial."""
    email_norm = _normalizar_email(payload.email)
    existente = db.scalar(select(Usuario).where(Usuario.email == email_norm))
    if existente is not None:
        raise ConflictError("RECURSO_DUPLICADO", "El correo electrónico ya está registrado.")

    usuario = Usuario(
        nombre=payload.nombre.strip(),
        email=email_norm,
        password_hash=hash_password(payload.password),
        rol=RolUsuario.CLIENTE,
        telefono=payload.telefono.strip() if payload.telefono else None,
        activo=True,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)

    token = create_access_token(usuario.id, usuario.rol)
    return AuthTokenResponse(usuario=UsuarioResponse.model_validate(usuario), access_token=token)


def autenticar_usuario(db: Session, payload: LoginRequest) -> AuthTokenResponse:
    """Valida credenciales de acceso sin revelar qué campo falló."""
    email_norm = _normalizar_email(payload.email)
    usuario = db.scalar(select(Usuario).where(Usuario.email == email_norm))
    if usuario is None or not usuario.activo or not verify_password(payload.password, usuario.password_hash):
        raise UnauthorizedError("Correo o contraseña incorrectos.")

    token = create_access_token(usuario.id, usuario.rol)
    return AuthTokenResponse(usuario=UsuarioResponse.model_validate(usuario), access_token=token)


def crear_usuario_interno(db: Session, payload: CrearUsuarioInternoRequest) -> Usuario:
    """Permite al Administrador dar de alta cuentas CAJERO_MESERO o ADMIN."""
    if payload.rol == RolUsuario.CLIENTE:
        raise ValidationAppError("Use el registro público para cuentas de cliente.")

    email_norm = _normalizar_email(payload.email)
    if db.scalar(select(Usuario).where(Usuario.email == email_norm)) is not None:
        raise ConflictError("RECURSO_DUPLICADO", "El correo electrónico ya está registrado.")

    usuario = Usuario(
        nombre=payload.nombre.strip(),
        email=email_norm,
        password_hash=hash_password(payload.password),
        rol=payload.rol,
        telefono=payload.telefono.strip() if payload.telefono else None,
        activo=True,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario
