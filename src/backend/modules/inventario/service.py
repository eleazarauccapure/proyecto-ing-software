"""Servicio de inventario: alertas de stock mínimo, kardex y descuento atómico por receta."""

from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.core.database import is_postgresql, utc_now
from backend.core.enums import TipoMovimientoInventario
from backend.core.exceptions import ConflictError, NotFoundError, ValidationAppError
from backend.modules.inventario.models import Insumo, MovimientoInventario
from backend.modules.inventario.schemas import (
    CrearInsumoRequest,
    InsumoResponse,
    RegistrarMovimientoRequest,
)


def a_insumo_response(insumo: Insumo) -> InsumoResponse:
    """Convierte modelo ORM Insumo a DTO incluyendo bandera calculada de alerta."""
    return InsumoResponse(
        id=insumo.id,
        nombre=insumo.nombre,
        unidad_medida=insumo.unidad_medida,
        stock_actual=insumo.stock_actual,
        stock_minimo=insumo.stock_minimo,
        activo=insumo.activo,
        en_alerta=insumo.stock_actual <= insumo.stock_minimo,
    )


def listar_insumos(db: Session, *, solo_alerta: bool = False) -> list[InsumoResponse]:
    """Lista insumos activos, opcionalmente filtrados por alerta de stock mínimo."""
    stmt = select(Insumo).where(Insumo.activo.is_(True)).order_by(Insumo.nombre)
    if solo_alerta:
        stmt = stmt.where(Insumo.stock_actual <= Insumo.stock_minimo)
    return [a_insumo_response(insumo) for insumo in db.scalars(stmt).all()]


def crear_insumo(db: Session, payload: CrearInsumoRequest) -> Insumo:
    """Registra un nuevo insumo validando unicidad de nombre."""
    nombre_limpio = payload.nombre.strip()
    if db.scalar(select(Insumo).where(Insumo.nombre == nombre_limpio)) is not None:
        raise ConflictError("RECURSO_DUPLICADO", f"El insumo '{nombre_limpio}' ya existe.")

    insumo = Insumo(
        nombre=nombre_limpio,
        unidad_medida=payload.unidad_medida,
        stock_actual=payload.stock_actual,
        stock_minimo=payload.stock_minimo,
    )
    db.add(insumo)
    db.commit()
    db.refresh(insumo)
    return insumo


def registrar_movimiento_manual(
    db: Session,
    *,
    insumo_id: str,
    payload: RegistrarMovimientoRequest,
    usuario_id: str,
) -> tuple[MovimientoInventario, Insumo]:
    """Registra entrada o ajuste manual validando que el saldo nunca quede negativo."""
    if payload.tipo not in (
        TipoMovimientoInventario.ENTRADA_COMPRA,
        TipoMovimientoInventario.AJUSTE_MERMA,
        TipoMovimientoInventario.AJUSTE_CORRECCION,
    ):
        raise ValidationAppError("Tipo de movimiento manual no permitido.")

    insumo = db.get(Insumo, insumo_id)
    if insumo is None or not insumo.activo:
        raise NotFoundError("Insumo no encontrado.")

    es_entrada = payload.tipo == TipoMovimientoInventario.ENTRADA_COMPRA
    nuevo_saldo = (
        insumo.stock_actual + payload.cantidad
        if es_entrada
        else insumo.stock_actual - payload.cantidad
    )
    if nuevo_saldo < Decimal(0):
        raise ValidationAppError("El ajuste dejaría el stock del insumo en valor negativo.")

    insumo.stock_actual = nuevo_saldo
    insumo.version += 1
    insumo.actualizado_en = utc_now()

    movimiento = MovimientoInventario(
        insumo_id=insumo.id,
        usuario_id=usuario_id,
        tipo=payload.tipo,
        cantidad=payload.cantidad,
        saldo_resultante=nuevo_saldo,
        motivo=payload.motivo.strip(),
    )
    db.add(movimiento)
    db.commit()
    db.refresh(movimiento)
    db.refresh(insumo)
    return movimiento, insumo


def descontar_insumos_atomico(
    db: Session,
    *,
    consumos_por_insumo: dict[str, Decimal],
    pedido_id: str,
    usuario_id: str | None,
    motivo: str,
) -> list[Insumo]:
    """Descuenta cantidades exactas dentro de la transacción activa (ADR-002).

    Retorna los insumos que quedaron en o por debajo de su stock_minimo tras el descuento.
    """
    if not consumos_por_insumo:
        return []

    insumos_en_alerta: list[Insumo] = []
    # Orden determinístico por ID para prevenir deadlocks en PostgreSQL.
    ids_ordenados = sorted(consumos_por_insumo.keys())
    stmt = select(Insumo).where(Insumo.id.in_(ids_ordenados)).order_by(Insumo.id)
    if is_postgresql(db):
        stmt = stmt.with_for_update()

    insumos = {insumo.id: insumo for insumo in db.scalars(stmt).all()}

    for insumo_id in ids_ordenados:
        requerido = consumos_por_insumo[insumo_id]
        if requerido <= Decimal(0):
            continue

        insumo = insumos.get(insumo_id)
        if insumo is None or not insumo.activo:
            raise ConflictError("STOCK_INSUFICIENTE", "Uno de los insumos requeridos no está activo.")

        # Actualización condicional atómica compatible con SQLite y PostgreSQL.
        res = db.execute(
            update(Insumo)
            .where(Insumo.id == insumo_id, Insumo.stock_actual >= requerido)
            .values(
                stock_actual=Insumo.stock_actual - requerido,
                version=Insumo.version + 1,
                actualizado_en=utc_now(),
            )
        )
        if res.rowcount != 1:
            raise ConflictError(
                "STOCK_INSUFICIENTE",
                f"Stock insuficiente del insumo '{insumo.nombre}'.",
                details=[{"field": "items", "reason": f"Insumo '{insumo.nombre}' insuficiente"}],
            )

        db.refresh(insumo)
        db.add(
            MovimientoInventario(
                insumo_id=insumo.id,
                pedido_id=pedido_id,
                usuario_id=usuario_id,
                tipo=TipoMovimientoInventario.SALIDA_PEDIDO,
                cantidad=requerido,
                saldo_resultante=insumo.stock_actual,
                motivo=motivo,
            )
        )
        if insumo.stock_actual <= insumo.stock_minimo:
            insumos_en_alerta.append(insumo)

    return insumos_en_alerta


def listar_kardex(db: Session, insumo_id: str, limit: int = 50) -> list[MovimientoInventario]:
    """Devuelve el historial cronológico descendente de movimientos de un insumo."""
    if db.get(Insumo, insumo_id) is None:
        raise NotFoundError("Insumo no encontrado.")
    stmt = (
        select(MovimientoInventario)
        .where(MovimientoInventario.insumo_id == insumo_id)
        .order_by(MovimientoInventario.creado_en.desc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())
