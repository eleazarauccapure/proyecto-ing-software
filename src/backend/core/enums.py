"""Enumeraciones compartidas de dominio alineadas al modelo de datos."""

from enum import StrEnum


class RolUsuario(StrEnum):
    CLIENTE = "CLIENTE"
    CAJERO_MESERO = "CAJERO_MESERO"
    ADMIN = "ADMIN"


class UnidadMedida(StrEnum):
    GRAMO = "g"
    MILILITRO = "ml"
    UNIDAD = "unidad"


class TipoExtra(StrEnum):
    AGREGAR = "AGREGAR"
    QUITAR = "QUITAR"


class TipoMovimientoInventario(StrEnum):
    ENTRADA_COMPRA = "ENTRADA_COMPRA"
    SALIDA_PEDIDO = "SALIDA_PEDIDO"
    AJUSTE_MERMA = "AJUSTE_MERMA"
    AJUSTE_CORRECCION = "AJUSTE_CORRECCION"
    REINTEGRO_CANCELACION = "REINTEGRO_CANCELACION"


class ModalidadPedido(StrEnum):
    RECOJO = "RECOJO"
    DELIVERY = "DELIVERY"
    LOCAL = "LOCAL"


class EstadoPedido(StrEnum):
    PENDIENTE = "PENDIENTE"
    CONFIRMADO = "CONFIRMADO"
    EN_PREPARACION = "EN_PREPARACION"
    LISTO = "LISTO"
    EN_CAMINO = "EN_CAMINO"
    ENTREGADO = "ENTREGADO"
    CANCELADO = "CANCELADO"


class MetodoPago(StrEnum):
    SIMULADO = "SIMULADO"
    CONTRAENTREGA = "CONTRAENTREGA"
    EFECTIVO_LOCAL = "EFECTIVO_LOCAL"
    POS_EXTERNO = "POS_EXTERNO"


class EstadoPago(StrEnum):
    PENDIENTE = "PENDIENTE"
    PAGADO = "PAGADO"
    FALLIDO = "FALLIDO"
    REEMBOLSADO_SIMULADO = "REEMBOLSADO_SIMULADO"


class EstadoReserva(StrEnum):
    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    EN_CURSO = "EN_CURSO"
    COMPLETADA = "COMPLETADA"
    CANCELADA = "CANCELADA"
    NO_SHOW = "NO_SHOW"
