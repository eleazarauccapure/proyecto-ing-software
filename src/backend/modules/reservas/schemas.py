"""Esquemas Pydantic de mesas y reservas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from backend.core.enums import EstadoReserva


class CrearMesaRequest(BaseModel):
    codigo: str = Field(min_length=1, max_length=20)
    capacidad: int = Field(ge=1, le=30)
    ubicacion: str | None = Field(default=None, max_length=60)


class MesaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    codigo: str
    capacidad: int
    ubicacion: str | None
    activa: bool


class DisponibilidadResponse(BaseModel):
    disponible: bool
    mesas_compatibles: list[MesaResponse]


class CrearReservaRequest(BaseModel):
    fecha_hora_inicio: datetime
    comensales: int = Field(ge=1, le=30)
    notas: str | None = Field(default=None, max_length=400)


class CambiarEstadoReservaRequest(BaseModel):
    estado: EstadoReserva


class ReservaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    codigo: str
    cliente_id: str
    mesa_id: str
    fecha_hora_inicio: datetime
    fecha_hora_fin: datetime
    comensales: int
    estado: EstadoReserva
    notas: str | None
    creado_en: datetime
