"""Modelo ORM del módulo de autenticación y usuarios."""

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base, new_uuid, utc_now
from backend.core.enums import RolUsuario


class Usuario(Base):
    """Representa cuentas de Cliente, Cajero/Mesero y Administrador."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint(
            "rol IN ('CLIENTE','CAJERO_MESERO','ADMIN')",
            name="rol_valido",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[RolUsuario] = mapped_column(
        Enum(RolUsuario, native_enum=False, length=20),
        nullable=False,
        default=RolUsuario.CLIENTE,
    )
    telefono: Mapped[str | None] = mapped_column(String(20), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
