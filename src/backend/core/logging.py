"""Logging estructurado JSON y seguimiento de trace_id por request."""

import json
import logging
import uuid
from contextvars import ContextVar

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

trace_id_ctx: ContextVar[str] = ContextVar("trace_id", default="-")


def get_trace_id() -> str:
    """Obtiene el trace_id activo en el contexto actual."""
    return trace_id_ctx.get()


class JsonFormatter(logging.Formatter):
    """Formateador de logs en JSON de una línea para observabilidad."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "trace_id": get_trace_id(),
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(debug: bool = False) -> None:
    """Inicializa el logger raíz con salida JSON estructurada."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(logging.DEBUG if debug else logging.INFO)


class TraceIdMiddleware(BaseHTTPMiddleware):
    """Asigna y propaga X-Trace-Id en cada solicitud HTTP."""

    async def dispatch(self, request: Request, call_next) -> Response:
        incoming_id = request.headers.get("X-Trace-Id")
        request_trace_id = incoming_id or f"req-{uuid.uuid4().hex[:10]}"
        token = trace_id_ctx.set(request_trace_id)
        try:
            response = await call_next(request)
            response.headers["X-Trace-Id"] = request_trace_id
            return response
        finally:
            trace_id_ctx.reset(token)
