"""Endpoints HTTP públicos y administrativos de catálogo y recetas."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.enums import RolUsuario
from backend.core.security import require_roles
from backend.modules.auth.models import Usuario
from backend.modules.catalogo import service
from backend.modules.catalogo.schemas import (
    ActualizarProductoRequest,
    ActualizarRecetaRequest,
    CategoriaConProductosResponse,
    CategoriaResponse,
    CrearCategoriaRequest,
    CrearProductoRequest,
    ProductoMenuResponse,
)

router = APIRouter(tags=["Catálogo y Recetas"])


@router.get("/catalogo/menu", response_model=list[CategoriaConProductosResponse])
def consultar_menu(
    db: Annotated[Session, Depends(get_db)],
    categoria_id: str | None = Query(default=None),
    buscar: str | None = Query(default=None),
) -> list[CategoriaConProductosResponse]:
    return service.obtener_menu_publico(db, categoria_id=categoria_id, buscar=buscar)


@router.get("/catalogo/productos/{producto_id}", response_model=ProductoMenuResponse)
def consultar_producto(
    producto_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> ProductoMenuResponse:
    return service.obtener_producto_detalle(db, producto_id)


@router.post("/admin/categorias", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear_categoria(
    payload: CrearCategoriaRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
):
    return service.crear_categoria(db, payload)


@router.post("/admin/productos", response_model=ProductoMenuResponse, status_code=status.HTTP_201_CREATED)
def crear_producto(
    payload: CrearProductoRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> ProductoMenuResponse:
    return service.crear_producto(db, payload)


@router.patch("/admin/productos/{producto_id}", status_code=status.HTTP_200_OK)
def actualizar_producto(
    producto_id: str,
    payload: ActualizarProductoRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> dict[str, object]:
    prod = service.actualizar_producto(db, producto_id, payload)
    return {
        "id": prod.id,
        "nombre": prod.nombre,
        "precio_base": str(prod.precio_base),
        "activo": prod.activo,
    }


@router.put("/admin/productos/{producto_id}/receta", response_model=ProductoMenuResponse)
def configurar_receta(
    producto_id: str,
    payload: ActualizarRecetaRequest,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
) -> ProductoMenuResponse:
    return service.reemplazar_receta_y_extras(db, producto_id, payload)
