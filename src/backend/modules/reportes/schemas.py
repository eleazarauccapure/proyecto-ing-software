"""Esquemas Pydantic del módulo de reportes diarios."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class TopProductoItem(BaseModel):
    producto_id: str
    nombre: str
    unidades: int
    total_vendido: Decimal


class ConsumoInsumoItem(BaseModel):
    insumo_id: str
    nombre: str
    unidad_medida: str
    cantidad_consumida: Decimal


class ReporteDiarioResponse(BaseModel):
    fecha: date
    modalidad: str
    total_ventas: Decimal
    cantidad_pedidos: int
    pedidos_cancelados: int
    ticket_promedio: Decimal
    por_metodo_pago: dict[str, Decimal]
    top_productos: list[TopProductoItem]
    consumo_insumos: list[ConsumoInsumoItem]
