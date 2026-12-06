"""Esquemas Pydantic del módulo de catálogo digital y recetas."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from backend.core.enums import TipoExtra


class CrearCategoriaRequest(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    orden: int = Field(default=0, ge=0)


class CategoriaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre: str
    orden: int
    activa: bool


class CrearProductoRequest(BaseModel):
    categoria_id: str
    nombre: str = Field(min_length=2, max_length=120)
    descripcion: str | None = None
    precio_base: Decimal = Field(gt=Decimal(0))
    imagen_url: str | None = Field(default=None, max_length=500)


class ActualizarProductoRequest(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=120)
    descripcion: str | None = None
    precio_base: Decimal | None = Field(default=None, gt=Decimal(0))
    imagen_url: str | None = Field(default=None, max_length=500)
    activo: bool | None = None


class RecetaItemInput(BaseModel):
    insumo_id: str
    cantidad_requerida: Decimal = Field(gt=Decimal(0))


class ProductoExtraInput(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    tipo: TipoExtra
    insumo_id: str | None = None
    precio_adicional: Decimal = Field(default=Decimal("0.00"), ge=Decimal(0))
    cantidad_insumo: Decimal = Field(default=Decimal("0.000"), ge=Decimal(0))


class ActualizarRecetaRequest(BaseModel):
    items: list[RecetaItemInput] = Field(min_length=1)
    extras: list[ProductoExtraInput] = Field(default_factory=list)


class ProductoExtraResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre: str
    tipo: TipoExtra
    precio_adicional: Decimal
    activo: bool


class ProductoMenuResponse(BaseModel):
    id: str
    categoria_id: str
    nombre: str
    descripcion: str | None
    precio_base: Decimal
    imagen_url: str | None
    disponible: bool
    extras: list[ProductoExtraResponse]


class CategoriaConProductosResponse(BaseModel):
    id: str
    nombre: str
    orden: int
    productos: list[ProductoMenuResponse]
