"""Endpoints HTTP de reportes diarios y exportación CSV."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from backend.core.database import get_db, utc_now
from backend.core.enums import ModalidadPedido, RolUsuario
from backend.core.security import require_roles
from backend.modules.auth.models import Usuario
from backend.modules.reportes import service
from backend.modules.reportes.schemas import ReporteDiarioResponse

router = APIRouter(prefix="/admin/reportes", tags=["Reportes"])


@router.get("/diario", response_model=ReporteDiarioResponse)
def consultar_reporte_diario(
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
    fecha: Annotated[date | None, Query()] = None,
    modalidad: Annotated[ModalidadPedido | None, Query()] = None,
) -> ReporteDiarioResponse:
    fecha_objetivo = fecha or utc_now().date()
    return service.generar_reporte_diario(db, fecha=fecha_objetivo, modalidad=modalidad)


@router.get("/diario/exportar")
def exportar_reporte_diario(
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[Usuario, Depends(require_roles(RolUsuario.ADMIN))],
    fecha: Annotated[date | None, Query()] = None,
    modalidad: Annotated[ModalidadPedido | None, Query()] = None,
) -> PlainTextResponse:
    fecha_objetivo = fecha or utc_now().date()
    reporte = service.generar_reporte_diario(db, fecha=fecha_objetivo, modalidad=modalidad)
    contenido = service.exportar_reporte_csv(reporte)
    headers = {
        "Content-Disposition": f'attachment; filename="reporte-{fecha_objetivo.isoformat()}.csv"'
    }
    return PlainTextResponse(content=contenido, media_type="text/csv; charset=utf-8", headers=headers)
