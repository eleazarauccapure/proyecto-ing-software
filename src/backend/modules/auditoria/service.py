"""Servicio de auditoría inmutable para registrar eventos operativos."""

from sqlalchemy.orm import Session

from backend.modules.auditoria.models import BitacoraEvento


def registrar_evento(
    db: Session,
    *,
    entidad: str,
    entidad_id: str,
    estado_nuevo: str,
    estado_anterior: str | None = None,
    pedido_id: str | None = None,
    usuario_id: str | None = None,
    detalle: str | None = None,
) -> BitacoraEvento:
    """Inserta un evento inmutable en la bitácora operativa dentro de la sesión actual."""
    evento = BitacoraEvento(
        entidad=entidad,
        entidad_id=entidad_id,
        pedido_id=pedido_id,
        usuario_id=usuario_id,
        estado_anterior=estado_anterior,
        estado_nuevo=estado_nuevo,
        detalle=detalle,
    )
    db.add(evento)
    return evento
