"""Reglas puras de dominio para pedidos: máquina de estados y validaciones."""

from backend.core.enums import EstadoPedido, ModalidadPedido
from backend.core.exceptions import ConflictError, ValidationAppError

TRANSICIONES_PEDIDO: dict[EstadoPedido, set[EstadoPedido]] = {
    EstadoPedido.PENDIENTE: {EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO},
    EstadoPedido.CONFIRMADO: {EstadoPedido.EN_PREPARACION, EstadoPedido.CANCELADO},
    EstadoPedido.EN_PREPARACION: {EstadoPedido.LISTO, EstadoPedido.CANCELADO},
    EstadoPedido.LISTO: {EstadoPedido.EN_CAMINO, EstadoPedido.ENTREGADO},
    EstadoPedido.EN_CAMINO: {EstadoPedido.ENTREGADO},
    EstadoPedido.ENTREGADO: set(),
    EstadoPedido.CANCELADO: set(),
}


def validar_transicion_pedido(
    estado_actual: EstadoPedido,
    nuevo_estado: EstadoPedido,
    modalidad: ModalidadPedido,
    motivo_cancelacion: str | None,
) -> None:
    """Verifica transición válida según arquitectura.md (sección 5.1) y RF-08."""
    permitidos = TRANSICIONES_PEDIDO.get(estado_actual, set())
    if nuevo_estado not in permitidos:
        raise ConflictError(
            "TRANSICION_ESTADO_INVALIDA",
            f"No es posible pasar el pedido de '{estado_actual}' a '{nuevo_estado}'.",
        )

    if nuevo_estado == EstadoPedido.EN_CAMINO and modalidad != ModalidadPedido.DELIVERY:
        raise ConflictError(
            "TRANSICION_ESTADO_INVALIDA",
            "El estado 'EN_CAMINO' aplica únicamente a pedidos en modalidad DELIVERY.",
        )

    if (
        nuevo_estado == EstadoPedido.ENTREGADO
        and estado_actual == EstadoPedido.LISTO
        and modalidad == ModalidadPedido.DELIVERY
    ):
        raise ConflictError(
            "TRANSICION_ESTADO_INVALIDA",
            "Un pedido DELIVERY debe pasar primero por 'EN_CAMINO' antes de 'ENTREGADO'.",
        )

    if (
        nuevo_estado == EstadoPedido.CANCELADO
        and estado_actual in (EstadoPedido.CONFIRMADO, EstadoPedido.EN_PREPARACION)
        and (not motivo_cancelacion or not motivo_cancelacion.strip())
    ):
        raise ValidationAppError(
            "Debe ingresar un motivo obligatorio para cancelar un pedido confirmado o en preparación."
        )
