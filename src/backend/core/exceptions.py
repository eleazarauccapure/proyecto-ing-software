"""Jerarquía de errores de dominio y manejadores HTTP uniformes."""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from backend.core.logging import get_trace_id

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Excepción base de negocio traducible al contrato estándar de error."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or []


class ValidationAppError(AppError):
    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        super().__init__("VALIDACION_ENTRADA", message, status.HTTP_400_BAD_REQUEST, details)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Credenciales inválidas o sesión expirada.") -> None:
        super().__init__("NO_AUTENTICADO", message, status.HTTP_401_UNAUTHORIZED)


class ForbiddenError(AppError):
    def __init__(self, message: str = "No tienes permisos para realizar esta acción.") -> None:
        super().__init__("PERMISOS_INSUFICIENTES", message, status.HTTP_403_FORBIDDEN)


class NotFoundError(AppError):
    def __init__(self, message: str = "El recurso solicitado no existe.") -> None:
        super().__init__("RECURSO_NO_ENCONTRADO", message, status.HTTP_404_NOT_FOUND)


class ConflictError(AppError):
    def __init__(
        self,
        code: str,
        message: str,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(code, message, status.HTTP_409_CONFLICT, details)


def _error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
                "trace_id": get_trace_id(),
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Registra los manejadores globales siguiendo contratos-api.md."""

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return _error_response(exc.status_code, exc.code, exc.message, exc.details)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "field": ".".join(str(part) for part in err.get("loc", [])),
                "reason": err.get("msg", "Valor inválido"),
            }
            for err in exc.errors()
        ]
        return _error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "ERROR_ESQUEMA",
            "Los datos enviados no cumplen el formato esperado.",
            details,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Error interno no controlado: %s", exc)
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "ERROR_INTERNO",
            "Ocurrió un error interno inesperado. Intenta nuevamente.",
        )
