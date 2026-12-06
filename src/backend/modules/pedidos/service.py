"""Servicio de pedidos: cálculo en servidor, descuento atómico, pagos y transiciones."""

import uuid
from collections import defaultdict
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.core.database import utc_now
from backend.core.enums import (
    EstadoPago,
    EstadoPedido,
    MetodoPago,
    ModalidadPedido,
    RolUsuario,
    TipoExtra,
)
from backend.core.exceptions import (
    ForbiddenError,
    NotFoundError,
    ValidationAppError,
)
from backend.modules.auditoria.service import registrar_evento
from backend.modules.catalogo.models import Producto, ProductoExtra
from backend.modules.inventario.models import Insumo
from backend.modules.inventario.service import descontar_insumos_atomico
from backend.modules.pedidos.domain import validar_transicion_pedido
from backend.modules.pedidos.models import Pago, Pedido, PedidoItem, PedidoItemExtra
from backend.modules.pedidos.schemas import (
    CambiarEstadoPedidoRequest,
    CrearPedidoClienteRequest,
    CrearPedidoLocalRequest,
    PedidoItemInput,
)
from backend.modules.reservas.models import Mesa


def _generar_codigo_pedido() -> str:
    fecha = utc_now().strftime("%Y%m%d")
    sufijo = uuid.uuid4().hex[:6].upper()
    return f"PED-{fecha}-{sufijo}"


def _cargar_pedido_completo(db: Session, pedido_id: str) -> Pedido:
    stmt = (
        select(Pedido)
        .where(Pedido.id == pedido_id)
        .options(
            selectinload(Pedido.items).selectinload(PedidoItem.extras),
            selectinload(Pedido.pago),
        )
    )
    pedido = db.scalar(stmt)
    if pedido is None:
        raise NotFoundError("Pedido no encontrado.")
    return pedido


def _preparar_lineas_y_consumos(
    db: Session, items_input: list[PedidoItemInput]
) -> tuple[list[PedidoItem], dict[str, Decimal], Decimal]:
    """Valida productos/extras activos, calcula precios en servidor y agrega consumos de receta."""
    prod_ids = {item.producto_id for item in items_input}
    stmt = (
        select(Producto)
        .where(Producto.id.in_(prod_ids), Producto.activo.is_(True))
        .options(selectinload(Producto.receta_items), selectinload(Producto.extras))
    )
    productos = {p.id: p for p in db.scalars(stmt).all()}

    consumos: dict[str, Decimal] = defaultdict(Decimal)
    pedido_items: list[PedidoItem] = []
    subtotal_general = Decimal("0.00")

    for entrada in items_input:
        producto = productos.get(entrada.producto_id)
        if producto is None:
            raise NotFoundError("Uno de los productos seleccionados no existe o está inactivo.")

        extras_por_id = {e.id: e for e in producto.extras if e.activo}
        extras_aplicados: list[ProductoExtra] = []
        extra_total = Decimal("0.00")

        for extra_id in entrada.extra_ids:
            extra = extras_por_id.get(extra_id)
            if extra is None:
                raise ValidationAppError("Personalización no válida para el producto seleccionado.")
            extras_aplicados.append(extra)
            extra_total += extra.precio_adicional

        precio_unitario = producto.precio_base + extra_total
        subtotal_item = precio_unitario * entrada.cantidad
        subtotal_general += subtotal_item

        # Consumo base de receta multiplicado por cantidad
        for receta_item in producto.receta_items:
            consumos[receta_item.insumo_id] += receta_item.cantidad_requerida * entrada.cantidad

        # Ajuste de inventario por extras AGREGAR
        for extra in extras_aplicados:
            if extra.tipo == TipoExtra.AGREGAR and extra.insumo_id and extra.cantidad_insumo > 0:
                consumos[extra.insumo_id] += extra.cantidad_insumo * entrada.cantidad

        pedido_item = PedidoItem(
            producto_id=producto.id,
            nombre_snapshot=producto.nombre,
            cantidad=entrada.cantidad,
            precio_unitario=precio_unitario,
            subtotal_item=subtotal_item,
            extras=[
                PedidoItemExtra(
                    producto_extra_id=extra.id,
                    nombre_snapshot=extra.nombre,
                    tipo=extra.tipo,
                    precio_adicional=extra.precio_adicional,
                )
                for extra in extras_aplicados
            ],
        )
        pedido_items.append(pedido_item)

    return pedido_items, dict(consumos), subtotal_general


def _crear_pedido_transaccional(
    db: Session,
    *,
    cliente_id: str | None,
    operador_id: str | None,
    mesa_id: str | None,
    modalidad: ModalidadPedido,
    direccion_entrega: str | None,
    telefono_contacto: str | None,
    metodo_pago: MetodoPago,
    estado_pago: EstadoPago,
    referencia_simulada: str | None,
    validado_por: str | None,
    items_input: list[PedidoItemInput],
    idempotency_key: str | None,
) -> tuple[Pedido, list[Insumo]]:
    """Orquesta creación atómica de pedido, pago, descuento por receta y bitácora."""
    if idempotency_key:
        previo = db.scalar(select(Pedido).where(Pedido.idempotency_key == idempotency_key))
        if previo is not None:
            return _cargar_pedido_completo(db, previo.id), []

    if mesa_id is not None:
        mesa = db.get(Mesa, mesa_id)
        if mesa is None or not mesa.activa:
            raise NotFoundError("La mesa indicada no existe o no está activa.")

    pedido_items, consumos, total = _preparar_lineas_y_consumos(db, items_input)
    pedido = Pedido(
        codigo=_generar_codigo_pedido(),
        cliente_id=cliente_id,
        operador_id=operador_id,
        mesa_id=mesa_id,
        modalidad=modalidad,
        estado=EstadoPedido.CONFIRMADO,
        direccion_entrega=direccion_entrega.strip() if direccion_entrega else None,
        telefono_contacto=telefono_contacto.strip() if telefono_contacto else None,
        subtotal=total,
        total=total,
        idempotency_key=idempotency_key,
        items=pedido_items,
    )
    db.add(pedido)
    db.flush()

    pago = Pago(
        pedido_id=pedido.id,
        metodo=metodo_pago,
        estado=estado_pago,
        monto=total,
        referencia_simulada=referencia_simulada,
        validado_por=validado_por,
        pagado_en=utc_now() if estado_pago == EstadoPago.PAGADO else None,
    )
    db.add(pago)

    insumos_alerta = descontar_insumos_atomico(
        db,
        consumos_por_insumo=consumos,
        pedido_id=pedido.id,
        usuario_id=operador_id or cliente_id,
        motivo=f"Salida automática por pedido {pedido.codigo}",
    )

    registrar_evento(
        db,
        entidad="PEDIDO",
        entidad_id=pedido.id,
        pedido_id=pedido.id,
        usuario_id=operador_id or cliente_id,
        estado_anterior=None,
        estado_nuevo=EstadoPedido.CONFIRMADO.value,
        detalle=f"Pedido {pedido.codigo} confirmado en modalidad {modalidad.value}",
    )

    db.commit()
    return _cargar_pedido_completo(db, pedido.id), insumos_alerta


def crear_pedido_cliente(
    db: Session,
    *,
    cliente_id: str,
    payload: CrearPedidoClienteRequest,
    idempotency_key: str | None = None,
) -> tuple[Pedido, list[Insumo]]:
    """Confirma un pedido web de cliente con pago simulado o contraentrega."""
    if payload.metodo_pago == MetodoPago.SIMULADO and payload.resultado_pago_simulado != "APROBADO":
        raise ValidationAppError("El pago simulado fue rechazado; no se confirmó el pedido.")

    es_simulado = payload.metodo_pago == MetodoPago.SIMULADO
    return _crear_pedido_transaccional(
        db,
        cliente_id=cliente_id,
        operador_id=None,
        mesa_id=None,
        modalidad=payload.modalidad,
        direccion_entrega=payload.direccion_entrega,
        telefono_contacto=payload.telefono_contacto,
        metodo_pago=payload.metodo_pago,
        estado_pago=EstadoPago.PAGADO if es_simulado else EstadoPago.PENDIENTE,
        referencia_simulada=f"SIM-{uuid.uuid4().hex[:8].upper()}" if es_simulado else None,
        validado_por=None,
        items_input=payload.items,
        idempotency_key=idempotency_key,
    )


def crear_pedido_local(
    db: Session,
    *,
    operador_id: str,
    payload: CrearPedidoLocalRequest,
    idempotency_key: str | None = None,
) -> tuple[Pedido, list[Insumo]]:
    """Registra una comanda presencial en mostrador o mesa por Cajero/Mesero."""
    if payload.metodo_pago not in (MetodoPago.EFECTIVO_LOCAL, MetodoPago.POS_EXTERNO):
        raise ValidationAppError("En pedidos locales use EFECTIVO_LOCAL o POS_EXTERNO.")

    estado_pago = EstadoPago.PAGADO if payload.pago_inmediato else EstadoPago.PENDIENTE
    return _crear_pedido_transaccional(
        db,
        cliente_id=None,
        operador_id=operador_id,
        mesa_id=payload.mesa_id,
        modalidad=ModalidadPedido.LOCAL,
        direccion_entrega=None,
        telefono_contacto=None,
        metodo_pago=payload.metodo_pago,
        estado_pago=estado_pago,
        referencia_simulada=None,
        validado_por=operador_id if payload.pago_inmediato else None,
        items_input=payload.items,
        idempotency_key=idempotency_key,
    )


def listar_pedidos_cliente(db: Session, cliente_id: str) -> list[Pedido]:
    stmt = (
        select(Pedido)
        .where(Pedido.cliente_id == cliente_id)
        .options(selectinload(Pedido.items).selectinload(PedidoItem.extras), selectinload(Pedido.pago))
        .order_by(Pedido.creado_en.desc())
    )
    return list(db.scalars(stmt).all())


def listar_pedidos_operacion(
    db: Session, *, estado: EstadoPedido | None = None, modalidad: ModalidadPedido | None = None
) -> list[Pedido]:
    stmt = (
        select(Pedido)
        .options(selectinload(Pedido.items).selectinload(PedidoItem.extras), selectinload(Pedido.pago))
        .order_by(Pedido.creado_en.asc())
    )
    if estado is not None:
        stmt = stmt.where(Pedido.estado == estado)
    if modalidad is not None:
        stmt = stmt.where(Pedido.modalidad == modalidad)
    return list(db.scalars(stmt).all())


def obtener_pedido_autorizado(db: Session, pedido_id: str, rol: RolUsuario, usuario_id: str) -> Pedido:
    pedido = _cargar_pedido_completo(db, pedido_id)
    if rol == RolUsuario.CLIENTE and pedido.cliente_id != usuario_id:
        raise ForbiddenError("No puedes consultar pedidos de otro cliente.")
    return pedido


def cambiar_estado_pedido(
    db: Session,
    *,
    pedido_id: str,
    payload: CambiarEstadoPedidoRequest,
    operador_id: str,
) -> tuple[Pedido, EstadoPedido]:
    """Valida máquina de estados, actualiza pedido y registra auditoría."""
    pedido = _cargar_pedido_completo(db, pedido_id)
    estado_anterior = pedido.estado

    validar_transicion_pedido(
        estado_actual=estado_anterior,
        nuevo_estado=payload.estado,
        modalidad=pedido.modalidad,
        motivo_cancelacion=payload.motivo_cancelacion,
    )

    pedido.estado = payload.estado
    if payload.estado == EstadoPedido.CANCELADO and payload.motivo_cancelacion:
        pedido.motivo_cancelacion = payload.motivo_cancelacion.strip()
    pedido.actualizado_en = utc_now()

    registrar_evento(
        db,
        entidad="PEDIDO",
        entidad_id=pedido.id,
        pedido_id=pedido.id,
        usuario_id=operador_id,
        estado_anterior=estado_anterior.value,
        estado_nuevo=payload.estado.value,
        detalle=pedido.motivo_cancelacion,
    )
    db.commit()
    return _cargar_pedido_completo(db, pedido.id), estado_anterior


def validar_pago_pedido(
    db: Session,
    *,
    pedido_id: str,
    metodo: MetodoPago,
    operador_id: str,
) -> Pedido:
    """Marca un pago pendiente (contraentrega o local) como PAGADO."""
    pedido = _cargar_pedido_completo(db, pedido_id)
    if pedido.pago is None:
        raise NotFoundError("El pedido no tiene registro de pago asociado.")
    if pedido.estado == EstadoPedido.CANCELADO:
        raise ValidationAppError("No se puede validar el pago de un pedido cancelado.")

    pedido.pago.metodo = metodo
    pedido.pago.estado = EstadoPago.PAGADO
    pedido.pago.validado_por = operador_id
    pedido.pago.pagado_en = utc_now()

    registrar_evento(
        db,
        entidad="PAGO",
        entidad_id=pedido.pago.id,
        pedido_id=pedido.id,
        usuario_id=operador_id,
        estado_anterior=EstadoPago.PENDIENTE.value,
        estado_nuevo=EstadoPago.PAGADO.value,
        detalle=f"Cobro validado vía {metodo.value}",
    )
    db.commit()
    return _cargar_pedido_completo(db, pedido.id)
