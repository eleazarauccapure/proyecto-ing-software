"""Modelos ORM de insumos y movimientos de inventario (kardex inmutable)."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.core.database import Base, new_uuid, utc_now
from backend.core.enums import TipoMovimientoInventario, UnidadMedida


class Insumo(Base):
    """Materia prima o insumo medible utilizado por las recetas."""

    __tablename__ = "insumos"
    __table_args__ = (
        CheckConstraint("unidad_medida IN ('g','ml','unidad')", name="unidad_medida_valida"),
        CheckConstraint("stock_actual >= 0", name="stock_actual_no_negativo"),
        CheckConstraint("stock_minimo >= 0", name="stock_minimo_no_negativo"),
        Index("idx_insumos_alerta", "activo", "stock_actual", "stock_minimo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    unidad_medida: Mapped[UnidadMedida] = mapped_column(
        Enum(
            UnidadMedida,
            native_enum=False,
            length=16,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
    )
    stock_actual: Mapped[Decimal] = mapped_column(
        Numeric(12, 3), nullable=False, default=Decimal("0.000")
    )
    stock_minimo: Mapped[Decimal] = mapped_column(
        Numeric(12, 3), nullable=False, default=Decimal("0.000")
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class MovimientoInventario(Base):
    """Registro cronológico inmutable de entradas, salidas y ajustes de stock."""

    __tablename__ = "movimientos_inventario"
    __table_args__ = (
        CheckConstraint(
            "tipo IN ('ENTRADA_COMPRA','SALIDA_PEDIDO','AJUSTE_MERMA',"
            "'AJUSTE_CORRECCION','REINTEGRO_CANCELACION')",
            name="tipo_movimiento_valido",
        ),
        CheckConstraint("cantidad > 0", name="cantidad_movimiento_positiva"),
        CheckConstraint("saldo_resultante >= 0", name="saldo_resultante_no_negativo"),
        Index("idx_mov_insumo_fecha", "insumo_id", "creado_en"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    insumo_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("insumos.id"), nullable=False
    )
    pedido_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("pedidos.id"), nullable=True
    )
    usuario_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=True
    )
    tipo: Mapped[TipoMovimientoInventario] = mapped_column(
        Enum(TipoMovimientoInventario, native_enum=False, length=30),
        nullable=False,
    )
    cantidad: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    saldo_resultante: Mapped[Decimal] = mapped_column(Numeric(12, 3), nullable=False)
    motivo: Mapped[str] = mapped_column(String(200), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
