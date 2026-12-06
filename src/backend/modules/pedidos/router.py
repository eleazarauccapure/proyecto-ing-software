"""Endpoints HTTP de pedidos para clientes y operación en cocina/caja."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.enums import EstadoPedido, ModalidadPedido, RolUsuario
from backend.core.security import get_current_user, require_roles
from backend.modules.auth.models import Usuario
from backend.modules.pedidos import service
from backend.modules.pedidos.schemas import (
    CambiarEstadoPedidoRequest,
    CrearPedidoClienteRequest,
    CrearPedidoLocalRequest,
    PedidoResponse,
    ValidarPagoRequest,
)
from backend.modules.tiempo_real.hub import hub_tiempo_real

router = APIRouter(tags=["Pedidos"])


async def _notificar_nuevo_pedido_y_alertas(pedido, insumos_alerta) -> None:
    await hub_tiempo_real.emitir_evento_pedido(
        event="pedido.creado",
        data={
            "pedido_id": pedido.id,
            "codigo": pedido.codigo,
            "modalidad": pedido.modalidad.value,
            "estado_nuevo": pedido.estado.value,
        },
        cliente_id=pedido.cliente_id,
    )
    for insumo in insumos_alerta:
        await hub_tiempo_real.emitir_alerta_stock_bajo(
            {
                "insumo_id": insumo.id,
                "nombre": insumo.nombre,
                "stock_actual": str(insumo.stock_actual),
                "stock_minimo": str(insumo.stock_minimo),
            }
        )


@router.post("/pedidos", response_model=PedidoResponse, status_code=status.HTTP_201_CREATED)
async def crear_pedido_cliente(
    payload: CrearPedidoClienteRequest,
    db: Annotated[Session, Depends(get_db)],
    cliente: Annotated[Usuario, Depends(require_roles(RolUsuario.CLIENTE))],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
):
    pedido, insumos_alerta = service.crear_pedido_cliente(
        db, cliente_id=cliente.id, payload=payload, idempotency_key=idempotency_key
    )
    await _notificar_nuevo_pedido_y_alertas(pedido, insumos_alerta)
    return pedido


@router.get("/pedidos/mios", response_model=list[PedidoResponse])
def mis_pedidos(
    db: Annotated[Session, Depends(get_db)],
    cliente: Annotated[Usuario, Depends(require_roles(RolUsuario.CLIENTE))],
):
    return service.listar_pedidos_cliente(db, cliente.id)


@router.get("/pedidos/{pedido_id}", response_model=PedidoResponse)
def detalle_pedido(
    pedido_id: str,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[Usuario, Depends(get_current_user)],
):
    return service.obtener_pedido_autorizado(db, pedido_id, user.rol, user.id)


@router.post(
    "/operacion/pedidos",
    response_model=PedidoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def crear_pedido_local(
    payload: CrearPedidoLocalRequest,
    db: Annotated[Session, Depends(get_db)],
    operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
):
    pedido, insumos_alerta = service.crear_pedido_local(
        db, operador_id=operador.id, payload=payload, idempotency_key=idempotency_key
    )
    await _notificar_nuevo_pedido_y_alertas(pedido, insumos_alerta)
    return pedido


@router.get("/operacion/pedidos", response_model=list[PedidoResponse])
def tablero_pedidos(
    db: Annotated[Session, Depends(get_db)],
    _operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
    estado: Annotated[EstadoPedido | None, Query()] = None,
    modalidad: Annotated[ModalidadPedido | None, Query()] = None,
):
    return service.listar_pedidos_operacion(db, estado=estado, modalidad=modalidad)


@router.patch("/operacion/pedidos/{pedido_id}/estado", response_model=PedidoResponse)
async def actualizar_estado_pedido(
    pedido_id: str,
    payload: CambiarEstadoPedidoRequest,
    db: Annotated[Session, Depends(get_db)],
    operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
):
    pedido, estado_anterior = service.cambiar_estado_pedido(
        db, pedido_id=pedido_id, payload=payload, operador_id=operador.id
    )
    await hub_tiempo_real.emitir_evento_pedido(
        event="pedido.estado_actualizado",
        data={
            "pedido_id": pedido.id,
            "codigo": pedido.codigo,
            "estado_anterior": estado_anterior.value,
            "estado_nuevo": pedido.estado.value,
        },
        cliente_id=pedido.cliente_id,
    )
    return pedido


@router.patch("/operacion/pedidos/{pedido_id}/pago", response_model=PedidoResponse)
def validar_pago(
    pedido_id: str,
    payload: ValidarPagoRequest,
    db: Annotated[Session, Depends(get_db)],
    operador: Annotated[Usuario, Depends(require_roles(RolUsuario.CAJERO_MESERO, RolUsuario.ADMIN))],
):
    return service.validar_pago_pedido(
        db, pedido_id=pedido_id, metodo=payload.metodo, operador_id=operador.id
    )
