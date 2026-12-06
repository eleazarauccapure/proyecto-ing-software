"""Modelos ORM de mesas y reservas del local."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base, new_uuid, utc_now
from backend.core.enums import EstadoReserva


class Mesa(Base):
    """Mesa física disponible en el salón para reservas o atención presencial."""

    __tablename__ = "mesas"
    __table_args__ = (CheckConstraint("capacidad > 0", name="capacidad_mesa_positiva"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    capacidad: Mapped[int] = mapped_column(Integer, nullable=False)
    ubicacion: Mapped[str | None] = mapped_column(String(60), nullable=True)
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class Reserva(Base):
    """Reserva de mesa por franja horaria con prevención de solapamientos."""

    __tablename__ = "reservas"
    __table_args__ = (
        CheckConstraint("fecha_hora_fin > fecha_hora_inicio", name="rango_horario_valido"),
        CheckConstraint("comensales > 0", name="comensales_positivos"),
        CheckConstraint(
            "estado IN ('PENDIENTE','CONFIRMADA','EN_CURSO','COMPLETADA','CANCELADA','NO_SHOW')",
            name="estado_reserva_valido",
        ),
        Index(
            "idx_reservas_mesa_rango",
            "mesa_id",
            "fecha_hora_inicio",
            "fecha_hora_fin",
            "estado",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    codigo: Mapped[str] = mapped_column(String(24), nullable=False, unique=True)
    cliente_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=False
    )
    mesa_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("mesas.id"), nullable=False
    )
    fecha_hora_inicio: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fecha_hora_fin: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    comensales: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[EstadoReserva] = mapped_column(
        Enum(EstadoReserva, native_enum=False, length=20),
        nullable=False,
        default=EstadoReserva.CONFIRMADA,
    )
    notas: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
