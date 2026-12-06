"""Modelos ORM de pedidos, ítems, personalizaciones aplicadas y pagos."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base, new_uuid, utc_now
from backend.core.enums import (
    EstadoPago,
    EstadoPedido,
    MetodoPago,
    ModalidadPedido,
    TipoExtra,
)


class Pedido(Base):
    """Comanda o pedido en modalidad recojo, delivery o consumo en local."""

    __tablename__ = "pedidos"
    __table_args__ = (
        CheckConstraint(
            "modalidad IN ('RECOJO','DELIVERY','LOCAL')",
            name="modalidad_pedido_valida",
        ),
        CheckConstraint(
            "estado IN ('PENDIENTE','CONFIRMADO','EN_PREPARACION','LISTO',"
            "'EN_CAMINO','ENTREGADO','CANCELADO')",
            name="estado_pedido_valido",
        ),
        CheckConstraint("subtotal >= 0", name="subtotal_no_negativo"),
        CheckConstraint("total >= 0", name="total_no_negativo"),
        Index("idx_pedidos_estado_creado", "estado", "creado_en"),
        Index("idx_pedidos_cliente_creado", "cliente_id", "creado_en"),
        Index("idx_pedidos_fecha_mod", "creado_en", "modalidad", "estado"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    codigo: Mapped[str] = mapped_column(String(24), nullable=False, unique=True)
    cliente_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=True
    )
    operador_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=True
    )
    mesa_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("mesas.id"), nullable=True
    )
    modalidad: Mapped[ModalidadPedido] = mapped_column(
        Enum(ModalidadPedido, native_enum=False, length=20), nullable=False
    )
    estado: Mapped[EstadoPedido] = mapped_column(
        Enum(EstadoPedido, native_enum=False, length=20),
        nullable=False,
        default=EstadoPedido.CONFIRMADO,
    )
    direccion_entrega: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telefono_contacto: Mapped[str | None] = mapped_column(String(20), nullable=True)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(
        String(64), nullable=True, unique=True
    )
    motivo_cancelacion: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    items: Mapped[list["PedidoItem"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan"
    )
    pago: Mapped["Pago | None"] = relationship(
        back_populates="pedido", uselist=False, cascade="all, delete-orphan"
    )


class PedidoItem(Base):
    """Línea de producto dentro de un pedido con snapshot histórico de precio."""

    __tablename__ = "pedido_items"
    __table_args__ = (
        CheckConstraint("cantidad > 0", name="cantidad_item_positiva"),
        CheckConstraint("precio_unitario >= 0", name="precio_item_no_negativo"),
        CheckConstraint("subtotal_item >= 0", name="subtotal_item_no_negativo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pedido_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pedidos.id"), nullable=False
    )
    producto_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("productos.id"), nullable=False
    )
    nombre_snapshot: Mapped[str] = mapped_column(String(120), nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    subtotal_item: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    pedido: Mapped["Pedido"] = relationship(back_populates="items")
    extras: Mapped[list["PedidoItemExtra"]] = relationship(
        back_populates="pedido_item", cascade="all, delete-orphan"
    )


class PedidoItemExtra(Base):
    """Snapshot de extras o exclusiones aplicadas a un ítem de pedido."""

    __tablename__ = "pedido_item_extras"
    __table_args__ = (
        CheckConstraint("tipo IN ('AGREGAR','QUITAR')", name="tipo_item_extra_valido"),
        CheckConstraint("precio_adicional >= 0", name="precio_item_extra_no_negativo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pedido_item_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pedido_items.id"), nullable=False
    )
    producto_extra_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("producto_extras.id"), nullable=False
    )
    nombre_snapshot: Mapped[str] = mapped_column(String(80), nullable=False)
    tipo: Mapped[TipoExtra] = mapped_column(
        Enum(TipoExtra, native_enum=False, length=20), nullable=False
    )
    precio_adicional: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    pedido_item: Mapped["PedidoItem"] = relationship(back_populates="extras")


class Pago(Base):
    """Registro de pago simulado, contraentrega o presencial asociado al pedido."""

    __tablename__ = "pagos"
    __table_args__ = (
        CheckConstraint(
            "metodo IN ('SIMULADO','CONTRAENTREGA','EFECTIVO_LOCAL','POS_EXTERNO')",
            name="metodo_pago_valido",
        ),
        CheckConstraint(
            "estado IN ('PENDIENTE','PAGADO','FALLIDO','REEMBOLSADO_SIMULADO')",
            name="estado_pago_valido",
        ),
        CheckConstraint("monto >= 0", name="monto_pago_no_negativo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    pedido_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pedidos.id"), nullable=False, unique=True
    )
    metodo: Mapped[MetodoPago] = mapped_column(
        Enum(MetodoPago, native_enum=False, length=25), nullable=False
    )
    estado: Mapped[EstadoPago] = mapped_column(
        Enum(EstadoPago, native_enum=False, length=25),
        nullable=False,
        default=EstadoPago.PENDIENTE,
    )
    monto: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    referencia_simulada: Mapped[str | None] = mapped_column(String(80), nullable=True)
    validado_por: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("usuarios.id"), nullable=True
    )
    pagado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    pedido: Mapped["Pedido"] = relationship(back_populates="pago")
