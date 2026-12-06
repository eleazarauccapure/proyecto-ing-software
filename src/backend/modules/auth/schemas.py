"""Esquemas Pydantic del módulo de autenticación y usuarios."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from backend.core.enums import RolUsuario


class RegistroClienteRequest(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    telefono: str | None = Field(default=None, max_length=20)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class CrearUsuarioInternoRequest(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    rol: RolUsuario
    telefono: str | None = Field(default=None, max_length=20)


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre: str
    email: EmailStr
    rol: RolUsuario
    telefono: str | None = None
    activo: bool


class AuthTokenResponse(BaseModel):
    usuario: UsuarioResponse
    access_token: str
    token_type: str = "bearer"
