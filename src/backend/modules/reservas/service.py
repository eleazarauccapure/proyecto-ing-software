"""Servicio de mesas y reservas con prevención de solapamientos horarios."""

import uuid
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.core.database import is_postgresql, utc_now
from backend.core.enums import EstadoReserva
from backend.core.exceptions import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationAppError,
)
from backend.modules.auditoria.service import registrar_evento
from backend.modules.reservas.domain import ESTADOS_RESERVA_ACTIVOS, validar_transicion_reserva
from backend.modules.reservas.models import Mesa, Reserva
from backend.modules.reservas.schemas import CrearMesaRequest, CrearReservaRequest


def _normalizar_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _mesas_disponibles_en_franja(
    db: Session,
    *,
    inicio: datetime,
    fin: datetime,
    comensales: int,
    bloquear: bool = False,
) -> list[Mesa]:
    """Busca mesas activas con capacidad suficiente sin reservas activas solapadas."""
    stmt_mesas = (
        select(Mesa)
        .where(Mesa.activa.is_(True), Mesa.capacidad >= comensales)
        .order_by(Mesa.capacidad.asc(), Mesa.codigo.asc())
    )
    if bloquear and is_postgresql(db):
        stmt_mesas = stmt_mesas.with_for_update()

    candidatas = list(db.scalars(stmt_mesas).all())
    if not candidatas:
        return []

    ocupadas_stmt = select(Reserva.mesa_id).where(
        and_(
            Reserva.mesa_id.in_([m.id for m in candidatas]),
            Reserva.estado.in_(ESTADOS_RESERVA_ACTIVOS),
            Reserva.fecha_hora_inicio < fin,
            Reserva.fecha_hora_fin > inicio,
        )
    )
    ocupadas = set(db.scalars(ocupadas_stmt).all())
    return [mesa for mesa in candidatas if mesa.id not in ocupadas]


def listar_mesas(db: Session, *, solo_activas: bool = True) -> list[Mesa]:
    stmt = select(Mesa).order_by(Mesa.codigo.asc())
    if solo_activas:
        stmt = stmt.where(Mesa.activa.is_(True))
    return list(db.scalars(stmt).all())


def crear_mesa(db: Session, payload: CrearMesaRequest) -> Mesa:
    codigo = payload.codigo.strip().upper()
    if db.scalar(select(Mesa).where(Mesa.codigo == codigo)) is not None:
        raise ConflictError("RECURSO_DUPLICADO", f"La mesa '{codigo}' ya existe.")
    mesa = Mesa(
        codigo=codigo,
        capacidad=payload.capacidad,
        ubicacion=payload.ubicacion.strip() if payload.ubicacion else None,
        activa=True,
    )
    db.add(mesa)
    db.commit()
    db.refresh(mesa)
    return mesa


def consultar_disponibilidad(
    db: Session, *, fecha_hora: datetime, comensales: int
) -> list[Mesa]:
    settings = get_settings()
    inicio = _normalizar_utc(fecha_hora)
    if inicio <= utc_now():
        raise ValidationAppError("La fecha y hora de reserva debe ser futura.")
    fin = inicio + timedelta(minutes=settings.reservation_duration_minutes)
    return _mesas_disponibles_en_franja(db, inicio=inicio, fin=fin, comensales=comensales)


def crear_reserva(db: Session, *, cliente_id: str, payload: CrearReservaRequest) -> Reserva:
    settings = get_settings()
    inicio = _normalizar_utc(payload.fecha_hora_inicio)
    if inicio <= utc_now():
        raise ValidationAppError("La fecha y hora de reserva debe ser futura.")
    fin = inicio + timedelta(minutes=settings.reservation_duration_minutes)

    disponibles = _mesas_disponibles_en_franja(
        db, inicio=inicio, fin=fin, comensales=payload.comensales, bloquear=True
    )
    if not disponibles:
        raise ConflictError(
            "SIN_DISPONIBILIDAD",
            "No hay mesas disponibles para esa fecha, hora y cantidad de comensales.",
        )

    mesa_asignada = disponibles[0]
    reserva = Reserva(
        codigo=f"RES-{inicio.strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}",
        cliente_id=cliente_id,
        mesa_id=mesa_asignada.id,
        fecha_hora_inicio=inicio,
        fecha_hora_fin=fin,
        comensales=payload.comensales,
        estado=EstadoReserva.CONFIRMADA,
        notas=payload.notas.strip() if payload.notas else None,
    )
    db.add(reserva)
    db.flush()
    registrar_evento(
        db,
        entidad="RESERVA",
        entidad_id=reserva.id,
        usuario_id=cliente_id,
        estado_anterior=None,
        estado_nuevo=EstadoReserva.CONFIRMADA.value,
        detalle=f"Mesa {mesa_asignada.codigo} asignada",
    )
    db.commit()
    db.refresh(reserva)
    return reserva


def listar_reservas_cliente(db: Session, cliente_id: str) -> list[Reserva]:
    stmt = (
        select(Reserva)
        .where(Reserva.cliente_id == cliente_id)
        .order_by(Reserva.fecha_hora_inicio.desc())
    )
    return list(db.scalars(stmt).all())


def listar_reservas_operacion(
    db: Session, *, fecha: date | None = None, estado: EstadoReserva | None = None
) -> list[Reserva]:
    stmt = select(Reserva).order_by(Reserva.fecha_hora_inicio.asc())
    if fecha is not None:
        inicio_dia = datetime.combine(fecha, time.min, tzinfo=UTC)
        fin_dia = datetime.combine(fecha, time.max, tzinfo=UTC)
        stmt = stmt.where(
            Reserva.fecha_hora_inicio >= inicio_dia, Reserva.fecha_hora_inicio <= fin_dia
        )
    if estado is not None:
        stmt = stmt.where(Reserva.estado == estado)
    return list(db.scalars(stmt).all())


def cancelar_reserva_cliente(db: Session, *, reserva_id: str, cliente_id: str) -> Reserva:
    settings = get_settings()
    reserva = db.get(Reserva, reserva_id)
    if reserva is None:
        raise NotFoundError("Reserva no encontrada.")
    if reserva.cliente_id != cliente_id:
        raise ForbiddenError("No puedes cancelar reservas de otro cliente.")

    validar_transicion_reserva(reserva.estado, EstadoReserva.CANCELADA)
    inicio_utc = _normalizar_utc(reserva.fecha_hora_inicio)
    anticipacion = inicio_utc - utc_now()
    if anticipacion < timedelta(minutes=settings.reservation_cancel_min_minutes):
        raise ValidationAppError(
            f"Las reservas solo pueden cancelarse con al menos {settings.reservation_cancel_min_minutes} minutos de anticipación."
        )

    estado_previo = reserva.estado
    reserva.estado = EstadoReserva.CANCELADA
    registrar_evento(
        db,
        entidad="RESERVA",
        entidad_id=reserva.id,
        usuario_id=cliente_id,
        estado_anterior=estado_previo.value,
        estado_nuevo=EstadoReserva.CANCELADA.value,
        detalle="Cancelada por cliente dentro del plazo permitido",
    )
    db.commit()
    db.refresh(reserva)
    return reserva


def cambiar_estado_reserva_operacion(
    db: Session, *, reserva_id: str, nuevo_estado: EstadoReserva, operador_id: str
) -> Reserva:
    reserva = db.get(Reserva, reserva_id)
    if reserva is None:
        raise NotFoundError("Reserva no encontrada.")

    estado_previo = reserva.estado
    validar_transicion_reserva(estado_previo, nuevo_estado)
    reserva.estado = nuevo_estado

    registrar_evento(
        db,
        entidad="RESERVA",
        entidad_id=reserva.id,
        usuario_id=operador_id,
        estado_anterior=estado_previo.value,
        estado_nuevo=nuevo_estado.value,
    )
    db.commit()
    db.refresh(reserva)
    return reserva
