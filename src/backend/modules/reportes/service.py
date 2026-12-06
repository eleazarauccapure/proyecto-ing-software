"""Servicio de reportes diarios de ventas y consumo de insumos."""

import csv
import io
from collections import defaultdict
from datetime import UTC, date, datetime, time
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.core.enums import EstadoPedido, ModalidadPedido, TipoMovimientoInventario
from backend.modules.inventario.models import Insumo, MovimientoInventario
from backend.modules.pedidos.models import Pedido
from backend.modules.reportes.schemas import (
    ConsumoInsumoItem,
    ReporteDiarioResponse,
    TopProductoItem,
)


def generar_reporte_diario(
    db: Session, *, fecha: date, modalidad: ModalidadPedido | None = None
) -> ReporteDiarioResponse:
    """Calcula métricas diarias excluyendo pedidos cancelados de las ventas netas (RF-13)."""
    inicio_dia = datetime.combine(fecha, time.min, tzinfo=UTC)
    fin_dia = datetime.combine(fecha, time.max, tzinfo=UTC)

    stmt = (
        select(Pedido)
        .where(Pedido.creado_en >= inicio_dia, Pedido.creado_en <= fin_dia)
        .options(selectinload(Pedido.items), selectinload(Pedido.pago))
    )
    if modalidad is not None:
        stmt = stmt.where(Pedido.modalidad == modalidad)

    pedidos = list(db.scalars(stmt).all())
    validos = [p for p in pedidos if p.estado != EstadoPedido.CANCELADO]
    cancelados = len(pedidos) - len(validos)

    total_ventas = sum((p.total for p in validos), start=Decimal("0.00"))
    ticket_promedio = (
        (total_ventas / len(validos)).quantize(Decimal("0.01")) if validos else Decimal("0.00")
    )

    por_metodo: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    productos_agg: dict[str, dict[str, object]] = {}

    for pedido in validos:
        if pedido.pago is not None:
            por_metodo[pedido.pago.metodo.value] += pedido.total
        for item in pedido.items:
            if item.producto_id not in productos_agg:
                productos_agg[item.producto_id] = {
                    "nombre": item.nombre_snapshot,
                    "unidades": 0,
                    "total": Decimal("0.00"),
                }
            productos_agg[item.producto_id]["unidades"] += item.cantidad
            productos_agg[item.producto_id]["total"] += item.subtotal_item

    top_productos = [
        TopProductoItem(
            producto_id=pid,
            nombre=str(data["nombre"]),
            unidades=int(data["unidades"]),
            total_vendido=Decimal(str(data["total"])),
        )
        for pid, data in sorted(
            productos_agg.items(), key=lambda par: int(par[1]["unidades"]), reverse=True
        )[:10]
    ]

    mov_stmt = select(MovimientoInventario).where(
        MovimientoInventario.creado_en >= inicio_dia,
        MovimientoInventario.creado_en <= fin_dia,
        MovimientoInventario.tipo == TipoMovimientoInventario.SALIDA_PEDIDO,
    )
    movimientos = list(db.scalars(mov_stmt).all())
    consumos_por_id: dict[str, Decimal] = defaultdict(lambda: Decimal("0.000"))
    for mov in movimientos:
        consumos_por_id[mov.insumo_id] += mov.cantidad

    insumos_map = (
        {
            ins.id: ins
            for ins in db.scalars(select(Insumo).where(Insumo.id.in_(consumos_por_id.keys()))).all()
        }
        if consumos_por_id
        else {}
    )
    consumo_insumos = [
        ConsumoInsumoItem(
            insumo_id=ins_id,
            nombre=insumos_map[ins_id].nombre if ins_id in insumos_map else ins_id,
            unidad_medida=insumos_map[ins_id].unidad_medida.value if ins_id in insumos_map else "-",
            cantidad_consumida=cantidad,
        )
        for ins_id, cantidad in consumos_por_id.items()
    ]

    return ReporteDiarioResponse(
        fecha=fecha,
        modalidad=modalidad.value if modalidad else "TODOS",
        total_ventas=total_ventas,
        cantidad_pedidos=len(validos),
        pedidos_cancelados=cancelados,
        ticket_promedio=ticket_promedio,
        por_metodo_pago=dict(por_metodo),
        top_productos=top_productos,
        consumo_insumos=consumo_insumos,
    )


def exportar_reporte_csv(reporte: ReporteDiarioResponse) -> str:
    """Serializa el resumen diario de ventas y productos en CSV UTF-8."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Fecha", "Modalidad", "Ventas Netas", "Pedidos Validos", "Cancelados", "Ticket Promedio"])
    writer.writerow(
        [
            reporte.fecha.isoformat(),
            reporte.modalidad,
            str(reporte.total_ventas),
            reporte.cantidad_pedidos,
            reporte.pedidos_cancelados,
            str(reporte.ticket_promedio),
        ]
    )
    writer.writerow([])
    writer.writerow(["Producto", "Unidades", "Total Vendido"])
    for prod in reporte.top_productos:
        writer.writerow([prod.nombre, prod.unidades, str(prod.total_vendido)])
    return buffer.getvalue()
