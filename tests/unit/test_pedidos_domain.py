"""Pruebas unitarias de la máquina de estados del dominio de pedidos (HU-07 / RF-08)."""

import pytest

from backend.core.enums import EstadoPedido, ModalidadPedido
from backend.core.exceptions import ConflictError, ValidationAppError
from backend.modules.pedidos.domain import validar_transicion_pedido


def test_debe_permitir_flujo_completo_delivery() -> None:
    transiciones = [
        (EstadoPedido.PENDIENTE, EstadoPedido.CONFIRMADO),
        (EstadoPedido.CONFIRMADO, EstadoPedido.EN_PREPARACION),
        (EstadoPedido.EN_PREPARACION, EstadoPedido.LISTO),
        (EstadoPedido.LISTO, EstadoPedido.EN_CAMINO),
        (EstadoPedido.EN_CAMINO, EstadoPedido.ENTREGADO),
    ]
    for actual, siguiente in transiciones:
        validar_transicion_pedido(actual, siguiente, ModalidadPedido.DELIVERY, None)


def test_debe_permitir_entrega_directa_desde_listo_en_recojo_y_local() -> None:
    for modalidad in (ModalidadPedido.RECOJO, ModalidadPedido.LOCAL):
        validar_transicion_pedido(
            EstadoPedido.LISTO, EstadoPedido.ENTREGADO, modalidad, None
        )


def test_debe_rechazar_retroceso_desde_estado_terminal_entregado() -> None:
    with pytest.raises(ConflictError) as exc_info:
        validar_transicion_pedido(
            EstadoPedido.ENTREGADO,
            EstadoPedido.EN_PREPARACION,
            ModalidadPedido.LOCAL,
            None,
        )
    assert exc_info.value.code == "TRANSICION_ESTADO_INVALIDA"


def test_debe_rechazar_en_camino_cuando_modalidad_no_es_delivery() -> None:
    with pytest.raises(ConflictError) as exc_info:
        validar_transicion_pedido(
            EstadoPedido.LISTO,
            EstadoPedido.EN_CAMINO,
            ModalidadPedido.RECOJO,
            None,
        )
    assert exc_info.value.code == "TRANSICION_ESTADO_INVALIDA"


def test_debe_exigir_en_camino_antes_de_entregado_en_delivery() -> None:
    with pytest.raises(ConflictError) as exc_info:
        validar_transicion_pedido(
            EstadoPedido.LISTO,
            EstadoPedido.ENTREGADO,
            ModalidadPedido.DELIVERY,
            None,
        )
    assert exc_info.value.code == "TRANSICION_ESTADO_INVALIDA"


def test_debe_exigir_motivo_al_cancelar_pedido_confirmado_o_en_preparacion() -> None:
    for estado in (EstadoPedido.CONFIRMADO, EstadoPedido.EN_PREPARACION):
        with pytest.raises(ValidationAppError) as exc_info:
            validar_transicion_pedido(
                estado, EstadoPedido.CANCELADO, ModalidadPedido.RECOJO, "   "
            )
        assert exc_info.value.code == "VALIDACION_ENTRADA"


def test_debe_permitir_cancelacion_cuando_tiene_motivo_valido() -> None:
    validar_transicion_pedido(
        EstadoPedido.CONFIRMADO,
        EstadoPedido.CANCELADO,
        ModalidadPedido.DELIVERY,
        "Cliente solicitó cambio de dirección fuera de zona",
    )
