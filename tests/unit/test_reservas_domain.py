"""Pruebas unitarias de la máquina de estados de reservas (HU-10 / RF-12)."""

import pytest

from backend.core.enums import EstadoReserva
from backend.core.exceptions import ConflictError
from backend.modules.reservas.domain import validar_transicion_reserva


def test_debe_permitir_ciclo_normal_reserva() -> None:
    validar_transicion_reserva(EstadoReserva.PENDIENTE, EstadoReserva.CONFIRMADA)
    validar_transicion_reserva(EstadoReserva.CONFIRMADA, EstadoReserva.EN_CURSO)
    validar_transicion_reserva(EstadoReserva.EN_CURSO, EstadoReserva.COMPLETADA)


def test_debe_permitir_cancelar_o_marcar_no_show_desde_confirmada() -> None:
    validar_transicion_reserva(EstadoReserva.CONFIRMADA, EstadoReserva.CANCELADA)
    validar_transicion_reserva(EstadoReserva.CONFIRMADA, EstadoReserva.NO_SHOW)


def test_debe_rechazar_transiciones_desde_estados_terminales() -> None:
    for terminal in (
        EstadoReserva.COMPLETADA,
        EstadoReserva.CANCELADA,
        EstadoReserva.NO_SHOW,
    ):
        with pytest.raises(ConflictError) as exc_info:
            validar_transicion_reserva(terminal, EstadoReserva.CONFIRMADA)
        assert exc_info.value.code == "TRANSICION_ESTADO_INVALIDA"
