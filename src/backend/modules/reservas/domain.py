"""Reglas puras de dominio para mesas y reservas."""

from backend.core.enums import EstadoReserva
from backend.core.exceptions import ConflictError

ESTADOS_RESERVA_ACTIVOS = (
    EstadoReserva.PENDIENTE,
    EstadoReserva.CONFIRMADA,
    EstadoReserva.EN_CURSO,
)

TRANSICIONES_RESERVA: dict[EstadoReserva, set[EstadoReserva]] = {
    EstadoReserva.PENDIENTE: {EstadoReserva.CONFIRMADA, EstadoReserva.CANCELADA},
    EstadoReserva.CONFIRMADA: {
        EstadoReserva.EN_CURSO,
        EstadoReserva.CANCELADA,
        EstadoReserva.NO_SHOW,
    },
    EstadoReserva.EN_CURSO: {EstadoReserva.COMPLETADA},
    EstadoReserva.COMPLETADA: set(),
    EstadoReserva.CANCELADA: set(),
    EstadoReserva.NO_SHOW: set(),
}


def validar_transicion_reserva(estado_actual: EstadoReserva, nuevo_estado: EstadoReserva) -> None:
    """Valida transición permitida en el ciclo de vida de una reserva."""
    if nuevo_estado not in TRANSICIONES_RESERVA.get(estado_actual, set()):
        raise ConflictError(
            "TRANSICION_ESTADO_INVALIDA",
            f"No es posible pasar la reserva de '{estado_actual}' a '{nuevo_estado}'.",
        )
