"""Endpoints HTTP de inventario, movimientos manuales y kardex."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.enums import RolUsuario
from backend.core.security import require_roles
from backend.modules.auth.models import Usuario
from backend.modules.inventario import service
from backend.modules.inventario.schemas import (
    CrearInsumoRequest,
    InsumoResponse,
    MovimientoConInsumoResponse,
    MovimientoResponse,
    RegistrarMovimientoRequest,
)

router = APIRouter(prefix="/admin/insumos", tags=["Inventario"])


@router.get("", response_model=list[InsumoResponse])
def listar_insumos(
    db: Annotated[Session, Depends(get_db)],
    _user: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN, RolUsuario.CAJERO_MESERO))],
    solo_alerta: bool = Query(default=False),
) -> list[InsumoResponse]:
    return service.listar_insumos(db, solo_alerta=solo_alerta)


@router.post("", response_model=InsumoResponse, status_code=status.HTTP_201_CREATED)
def crear_insumo(
    payload: CrearInsumoRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> InsumoResponse:
    insumo = service.crear_insumo(db, payload)
    return service.a_insumo_response(insumo)


@router.post(
    "/{insumo_id}/movimientos",
    response_model=MovimientoConInsumoResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_movimiento(
    insumo_id: str,
    payload: RegistrarMovimientoRequest,
    db: Annotated[Session, Depends(get_db)],
    admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> MovimientoConInsumoResponse:
    mov, insumo = service.registrar_movimiento_manual(
        db, insumo_id=insumo_id, payload=payload, usuario_id=admin.id
    )
    return MovimientoConInsumoResponse(
        movimiento=MovimientoResponse.model_validate(mov),
        insumo_actualizado=service.a_insumo_response(insumo),
    )


@router.get("/{insumo_id}/kardex", response_model=list[MovimientoResponse])
def consultar_kardex(
    insumo_id: str,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
    limit: int = Query(default=50, ge=1, le=200),
) -> list[MovimientoResponse]:
    return [MovimientoResponse.model_validate(m) for m in service.listar_kardex(db, insumo_id, limit)]
