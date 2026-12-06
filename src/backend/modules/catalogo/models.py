"""Modelos ORM de catálogo, recetas y personalización de extras."""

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
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.database import Base, new_uuid, utc_now
from backend.core.enums import TipoExtra


class Categoria(Base):
    """Categorías del menú digital (Pizzas, Sándwiches, Bebidas, Extras)."""

    __tablename__ = "categorias"
    __table_args__ = (CheckConstraint("orden >= 0", name="orden_no_negativo"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    nombre: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    orden: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    productos: Mapped[list["Producto"]] = relationship(back_populates="categoria")


class Producto(Base):
    """Producto vendible en el catálogo con referencia a categoría y receta."""

    __tablename__ = "productos"
    __table_args__ = (
        CheckConstraint("precio_base > 0", name="precio_base_positivo"),
        UniqueConstraint("categoria_id", "nombre", name="uq_producto_categoria_nombre"),
        Index("idx_productos_cat_activo", "categoria_id", "activo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    categoria_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("categorias.id"), nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    precio_base: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    imagen_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    categoria: Mapped["Categoria"] = relationship(back_populates="productos")
    receta_items: Mapped[list["RecetaItem"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan"
    )
    extras: Mapped[list["ProductoExtra"]] = relationship(
        back_populates="producto", cascade="all, delete-orphan"
    )


class RecetaItem(Base):
    """Insumo base requerido por unidad de producto para descuento automático."""

    __tablename__ = "receta_items"
    __table_args__ = (
        CheckConstraint("cantidad_requerida > 0", name="cantidad_receta_positiva"),
        UniqueConstraint("producto_id", "insumo_id", name="uq_receta_producto_insumo"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    producto_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("productos.id"), nullable=False
    )
    insumo_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("insumos.id"), nullable=False
    )
    cantidad_requerida: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)

    producto: Mapped["Producto"] = relationship(back_populates="receta_items")


class ProductoExtra(Base):
    """Opciones permitidas de personalización (agregar extra o quitar ingrediente)."""

    __tablename__ = "producto_extras"
    __table_args__ = (
        CheckConstraint("tipo IN ('AGREGAR','QUITAR')", name="tipo_extra_valido"),
        CheckConstraint("precio_adicional >= 0", name="precio_extra_no_negativo"),
        CheckConstraint("cantidad_insumo >= 0", name="cantidad_insumo_extra_no_negativa"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    producto_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("productos.id"), nullable=False
    )
    insumo_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("insumos.id"), nullable=True
    )
    nombre: Mapped[str] = mapped_column(String(80), nullable=False)
    tipo: Mapped[TipoExtra] = mapped_column(
        Enum(TipoExtra, native_enum=False, length=20), nullable=False
    )
    precio_adicional: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )
    cantidad_insumo: Mapped[Decimal] = mapped_column(
        Numeric(10, 3), nullable=False, default=Decimal("0.000")
    )
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    producto: Mapped["Producto"] = relationship(back_populates="extras")
