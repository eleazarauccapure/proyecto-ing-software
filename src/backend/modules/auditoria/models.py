"""Modelo ORM de bitácora de auditoría operativa."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base, new_uuid, utc_now


class BitacoraEvento(Base):
    """Registro inmutable de transiciones de estado y eventos críticos."""

    __tablename__ = "bitacora_eventos"
    __table_args__ = (Index("idx_bitacora_entidad", "entidad", "entidad_id", "creado_en"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    entidad: Mapped[str] = mapped_column(String(30), nullable=False)
    entidad_id: Mapped[str] = mapped_column(String(36), nullable=False)
    pedido_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("pedidos.id"), nullable=True
    )
    usuario_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=True
    )
    estado_anterior: Mapped[str | None] = mapped_column(String(30), nullable=True)
    estado_nuevo: Mapped[str] = mapped_column(String(30), nullable=False)
    detalle: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
