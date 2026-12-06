"""Esquemas Pydantic del módulo de inventario y kardex."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from backend.core.enums import TipoMovimientoInventario, UnidadMedida


class CrearInsumoRequest(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    unidad_medida: UnidadMedida
    stock_actual: Decimal = Field(ge=Decimal(0))
    stock_minimo: Decimal = Field(ge=Decimal(0))


class InsumoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre: str
    unidad_medida: UnidadMedida
    stock_actual: Decimal
    stock_minimo: Decimal
    activo: bool
    en_alerta: bool = False


class RegistrarMovimientoRequest(BaseModel):
    tipo: TipoMovimientoInventario
    cantidad: Decimal = Field(gt=Decimal(0))
    motivo: str = Field(min_length=3, max_length=200)


class MovimientoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    insumo_id: str
    pedido_id: str | None
    usuario_id: str | None
    tipo: TipoMovimientoInventario
    cantidad: Decimal
    saldo_resultante: Decimal
    motivo: str
    creado_en: datetime


class MovimientoConInsumoResponse(BaseModel):
    movimiento: MovimientoResponse
    insumo_actualizado: InsumoResponse
