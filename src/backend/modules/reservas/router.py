"""Endpoints HTTP de mesas y reservas."""

from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.enums import EstadoReserva, RolUsuario
from backend.core.security import require_roles
from backend.modules.auth.models import Usuario
from backend.modules.reservas import service
from backend.modules.reservas.schemas import (
    CambiarEstadoReservaRequest,
    CrearMesaRequest,
    CrearReservaRequest,
    DisponibilidadResponse,
    MesaResponse,
    ReservaResponse,
)

router = APIRouter(tags=["Mesas y Reservas"])


@router.get("/mesas", response_model=list[MesaResponse])
def listar_mesas(
    db: Annotated[Session, Depends(get_db)],
    _operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
    activas: bool = Query(default=True),
):
    return service.listar_mesas(db, solo_activas=activas)


@router.post("/admin/mesas", response_model=MesaResponse, status_code=status.HTTP_201_CREATED)
def crear_mesa(
    payload: CrearMesaRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
):
    return service.crear_mesa(db, payload)


@router.get("/reservas/disponibilidad", response_model=DisponibilidadResponse)
def consultar_disponibilidad(
    db: Annotated[Session, Depends(get_db)],
    _user: Annotated[
        Usuario,
        Depends(require_roles(RolUsuario.CLIENTE, RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN)),
    ],
    fecha_hora: Annotated[datetime, Query()],
    comensales: Annotated[int, Query(ge=1, le=30)],
) -> DisponibilidadResponse:
    mesas = service.consultar_disponibilidad(db, fecha_hora=fecha_hora, comensales=comensales)
    return DisponibilidadResponse(
        disponible=len(mesas) > 0,
        mesas_compatibles=[MesaResponse.model_validate(m) for m in mesas],
    )


@router.post("/reservas", response_model=ReservaResponse, status_code=status.HTTP_201_CREATED)
def crear_reserva(
    payload: CrearReservaRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[Usuario, Depends(require_roles(RolUsuario.CLIENTE, RolUsuario.CAJERO_MESERO))],
):
    return service.crear_reserva(db, cliente_id=user.id, payload=payload)


@router.get("/reservas/mias", response_model=list[ReservaResponse])
def mis_reservas(
    db: Annotated[Session, Depends(get_db)],
    cliente: Annotated[Usuario, Depends(require_roles(RolUsuario.CLIENTE))],
):
    return service.listar_reservas_cliente(db, cliente.id)


@router.patch("/reservas/{reserva_id}/cancelar", response_model=ReservaResponse)
def cancelar_reserva(
    reserva_id: str,
    db: Annotated[Session, Depends(get_db)],
    cliente: Annotated[Usuario, Depends(require_roles(RolUsuario.CLIENTE))],
):
    return service.cancelar_reserva_cliente(db, reserva_id=reserva_id, cliente_id=cliente.id)


@router.get("/operacion/reservas", response_model=list[ReservaResponse])
def agenda_reservas(
    db: Annotated[Session, Depends(get_db)],
    _operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
    fecha: Annotated[date | None, Query()] = None,
    estado: Annotated[EstadoReserva | None, Query()] = None,
):
    return service.listar_reservas_operacion(db, fecha=fecha, estado=estado)


@router.patch("/operacion/reservas/{reserva_id}/estado", response_model=ReservaResponse)
def actualizar_estado_reserva(
    reserva_id: str,
    payload: CambiarEstadoReservaRequest,
    db: Annotated[Session, Depends(get_db)],
    operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
):
    return service.cambiar_estado_reserva_operacion(
        db, reserva_id=reserva_id, nuevo_estado=payload.estado, operador_id=operador.id
    )
