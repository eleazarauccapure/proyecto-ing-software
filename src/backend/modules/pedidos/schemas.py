"""Esquemas Pydantic del módulo de pedidos y pagos."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.core.enums import EstadoPago, EstadoPedido, MetodoPago, ModalidadPedido, TipoExtra


class PedidoItemInput(BaseModel):
    producto_id: str
    cantidad: int = Field(ge=1)
    extra_ids: list[str] = Field(default_factory=list)


class CrearPedidoClienteRequest(BaseModel):
    modalidad: ModalidadPedido
    direccion_entrega: str | None = Field(default=None, max_length=255)
    telefono_contacto: str | None = Field(default=None, max_length=20)
    metodo_pago: MetodoPago
    resultado_pago_simulado: str = Field(default="APROBADO")
    items: list[PedidoItemInput] = Field(min_length=1)

    @model_validator(mode="after")
    def validar_delivery(self) -> "CrearPedidoClienteRequest":
        if self.modalidad == ModalidadPedido.LOCAL:
            raise ValueError("La modalidad LOCAL debe registrarse por un Cajero/Mesero.")
        if self.modalidad == ModalidadPedido.DELIVERY:
            if not self.direccion_entrega or len(self.direccion_entrega.strip()) < 8:
                raise ValueError("En modalidad DELIVERY la dirección es obligatoria (mín. 8 caracteres).")
            if not self.telefono_contacto or len(self.telefono_contacto.strip()) < 7:
                raise ValueError("En modalidad DELIVERY el teléfono de contacto es obligatorio.")
        if self.metodo_pago not in (MetodoPago.SIMULADO, MetodoPago.CONTRAENTREGA):
            raise ValueError("Método de pago no permitido para pedidos web de cliente.")
        return self


class CrearPedidoLocalRequest(BaseModel):
    mesa_id: str | None = None
    pago_inmediato: bool = False
    metodo_pago: MetodoPago = MetodoPago.EFECTIVO_LOCAL
    items: list[PedidoItemInput] = Field(min_length=1)


class CambiarEstadoPedidoRequest(BaseModel):
    estado: EstadoPedido
    motivo_cancelacion: str | None = Field(default=None, max_length=500)


class ValidarPagoRequest(BaseModel):
    metodo: MetodoPago


class PedidoItemExtraResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre_snapshot: str
    tipo: TipoExtra
    precio_adicional: Decimal


class PedidoItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    producto_id: str
    nombre_snapshot: str
    cantidad: int
    precio_unitario: Decimal
    subtotal_item: Decimal
    extras: list[PedidoItemExtraResponse] = Field(default_factory=list)


class PagoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    metodo: MetodoPago
    estado: EstadoPago
    monto: Decimal
    referencia_simulada: str | None
    pagado_en: datetime | None


class PedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    codigo: str
    modalidad: ModalidadPedido
    estado: EstadoPedido
    mesa_id: str | None
    direccion_entrega: str | None
    telefono_contacto: str | None
    subtotal: Decimal
    total: Decimal
    motivo_cancelacion: str | None
    creado_en: datetime
    actualizado_en: datetime
    items: list[PedidoItemResponse] = Field(default_factory=list)
    pago: PagoResponse | None = None
