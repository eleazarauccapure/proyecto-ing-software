"""Lógica de negocio de catálogo, disponibilidad por stock y recetas."""

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.core.exceptions import ConflictError, NotFoundError
from backend.modules.catalogo.models import Categoria, Producto, ProductoExtra, RecetaItem
from backend.modules.catalogo.schemas import (
    ActualizarProductoRequest,
    ActualizarRecetaRequest,
    CategoriaConProductosResponse,
    CrearCategoriaRequest,
    CrearProductoRequest,
    ProductoExtraResponse,
    ProductoMenuResponse,
)
from backend.modules.inventario.models import Insumo


def _producto_disponible(producto: Producto, stock_por_insumo: dict[str, Decimal]) -> bool:
    """Determina si todos los insumos obligatorios de la receta tienen stock para >= 1 unidad."""
    if not producto.receta_items:
        return True
    return all(
        stock_por_insumo.get(item.insumo_id, Decimal(0)) >= item.cantidad_requerida
        for item in producto.receta_items
    )


def _a_producto_menu(
    producto: Producto, stock_por_insumo: dict[str, Decimal]
) -> ProductoMenuResponse:
    return ProductoMenuResponse(
        id=producto.id,
        categoria_id=producto.categoria_id,
        nombre=producto.nombre,
        descripcion=producto.descripcion,
        precio_base=producto.precio_base,
        imagen_url=producto.imagen_url,
        disponible=_producto_disponible(producto, stock_por_insumo),
        extras=[ProductoExtraResponse.model_validate(e) for e in producto.extras if e.activo],
    )


def _cargar_stock_insumos(db: Session) -> dict[str, Decimal]:
    insumos = db.scalars(select(Insumo).where(Insumo.activo.is_(True))).all()
    return {insumo.id: insumo.stock_actual for insumo in insumos}


def obtener_menu_publico(
    db: Session, *, categoria_id: str | None = None, buscar: str | None = None
) -> list[CategoriaConProductosResponse]:
    """Retorna categorías y productos activos evaluando disponibilidad real en inventario."""
    cat_stmt = select(Categoria).where(Categoria.activa.is_(True)).order_by(Categoria.orden)
    if categoria_id:
        cat_stmt = cat_stmt.where(Categoria.id == categoria_id)
    categorias = list(db.scalars(cat_stmt).all())

    prod_stmt = (
        select(Producto)
        .where(Producto.activo.is_(True))
        .options(selectinload(Producto.receta_items), selectinload(Producto.extras))
        .order_by(Producto.nombre)
    )
    if categoria_id:
        prod_stmt = prod_stmt.where(Producto.categoria_id == categoria_id)
    if buscar:
        prod_stmt = prod_stmt.where(Producto.nombre.ilike(f"%{buscar.strip()}%"))
    productos = list(db.scalars(prod_stmt).all())

    stock_por_insumo = _cargar_stock_insumos(db)
    agrupados: dict[str, list[ProductoMenuResponse]] = {cat.id: [] for cat in categorias}
    for prod in productos:
        if prod.categoria_id in agrupados:
            agrupados[prod.categoria_id].append(_a_producto_menu(prod, stock_por_insumo))

    return [
        CategoriaConProductosResponse(
            id=cat.id,
            nombre=cat.nombre,
            orden=cat.orden,
            productos=agrupados[cat.id],
        )
        for cat in categorias
    ]


def obtener_producto_detalle(db: Session, producto_id: str) -> ProductoMenuResponse:
    """Obtiene detalle público de un producto activo con su disponibilidad actual."""
    stmt = (
        select(Producto)
        .where(Producto.id == producto_id, Producto.activo.is_(True))
        .options(selectinload(Producto.receta_items), selectinload(Producto.extras))
    )
    producto = db.scalar(stmt)
    if producto is None:
        raise NotFoundError("Producto no encontrado.")
    stock_por_insumo = _cargar_stock_insumos(db)
    return _a_producto_menu(producto, stock_por_insumo)


def crear_categoria(db: Session, payload: CrearCategoriaRequest) -> Categoria:
    nombre = payload.nombre.strip()
    if db.scalar(select(Categoria).where(Categoria.nombre == nombre)) is not None:
        raise ConflictError("RECURSO_DUPLICADO", f"La categoría '{nombre}' ya existe.")
    categoria = Categoria(nombre=nombre, orden=payload.orden)
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria


def crear_producto(db: Session, payload: CrearProductoRequest) -> ProductoMenuResponse:
    if db.get(Categoria, payload.categoria_id) is None:
        raise NotFoundError("Categoría no encontrada.")

    nombre = payload.nombre.strip()
    duplicado = db.scalar(
        select(Producto).where(
            Producto.categoria_id == payload.categoria_id, Producto.nombre == nombre
        )
    )
    if duplicado is not None:
        raise ConflictError(
            "RECURSO_DUPLICADO", f"Ya existe el producto '{nombre}' en esta categoría."
        )

    producto = Producto(
        categoria_id=payload.categoria_id,
        nombre=nombre,
        descripcion=payload.descripcion,
        precio_base=payload.precio_base,
        imagen_url=payload.imagen_url,
        activo=True,
    )
    db.add(producto)
    db.commit()
    return obtener_producto_detalle(db, producto.id)


def actualizar_producto(
    db: Session, producto_id: str, payload: ActualizarProductoRequest
) -> Producto:
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise NotFoundError("Producto no encontrado.")

    if payload.nombre is not None:
        producto.nombre = payload.nombre.strip()
    if payload.descripcion is not None:
        producto.descripcion = payload.descripcion
    if payload.precio_base is not None:
        producto.precio_base = payload.precio_base
    if payload.imagen_url is not None:
        producto.imagen_url = payload.imagen_url
    if payload.activo is not None:
        producto.activo = payload.activo

    db.commit()
    db.refresh(producto)
    return producto


def reemplazar_receta_y_extras(
    db: Session, producto_id: str, payload: ActualizarRecetaRequest
) -> ProductoMenuResponse:
    """Reemplaza atómicamente la receta y extras permitidos de un producto."""
    stmt = (
        select(Producto)
        .where(Producto.id == producto_id)
        .options(selectinload(Producto.receta_items), selectinload(Producto.extras))
    )
    producto = db.scalar(stmt)
    if producto is None:
        raise NotFoundError("Producto no encontrado.")

    insumo_ids = {item.insumo_id for item in payload.items}
    insumo_ids.update(extra.insumo_id for extra in payload.extras if extra.insumo_id)
    existentes = set(db.scalars(select(Insumo.id).where(Insumo.id.in_(insumo_ids))).all())
    if existentes != insumo_ids:
        raise NotFoundError("Uno o más insumos indicados no existen en inventario.")

    producto.receta_items.clear()
    producto.extras.clear()
    db.flush()

    for item in payload.items:
        producto.receta_items.append(
            RecetaItem(insumo_id=item.insumo_id, cantidad_requerida=item.cantidad_requerida)
        )
    for extra in payload.extras:
        producto.extras.append(
            ProductoExtra(
                nombre=extra.nombre.strip(),
                tipo=extra.tipo,
                insumo_id=extra.insumo_id,
                precio_adicional=extra.precio_adicional,
                cantidad_insumo=extra.cantidad_insumo,
                activo=True,
            )
        )

    db.commit()
    return obtener_producto_detalle(db, producto.id)
