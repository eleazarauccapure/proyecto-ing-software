"""Endpoints HTTP de autenticación y gestión de usuarios internos."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.enums import RolUsuario
from backend.core.security import get_current_user, require_roles
from backend.modules.auth import service
from backend.modules.auth.models import Usuario
from backend.modules.auth.schemas import (
    AuthTokenResponse,
    CrearUsuarioInternoRequest,
    LoginRequest,
    RegistroClienteRequest,
    UsuarioResponse,
)

router = APIRouter(tags=["Autenticación"])


@router.post("/auth/registro", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def registro_cliente(
    payload: RegistroClienteRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthTokenResponse:
    return service.registrar_cliente(db, payload)


@router.post("/auth/login", response_model=AuthTokenResponse)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthTokenResponse:
    return service.autenticar_usuario(db, payload)


@router.get("/auth/me", response_model=UsuarioResponse)
def perfil_actual(current_user: Annotated[Usuario, Depends(get_current_user)]) -> Usuario:
    return current_user


@router.post("/admin/usuarios", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def crear_usuario_interno(
    payload: CrearUsuarioInternoRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> Usuario:
    return service.crear_usuario_interno(db, payload)
