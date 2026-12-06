"""Punto de entrada principal de la API FastAPI (Monolito Modular)."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.core.config import get_settings
from backend.core.exceptions import register_exception_handlers
from backend.core.logging import TraceIdMiddleware, configure_logging
from backend.modules.auth.router import router as auth_router
from backend.modules.catalogo.router import router as catalogo_router
from backend.modules.inventario.router import router as inventario_router
from backend.modules.pedidos.router import router as pedidos_router
from backend.modules.reportes.router import router as reportes_router
from backend.modules.reservas.router import router as reservas_router
from backend.modules.tiempo_real.router import router as tiempo_real_router


def create_app() -> FastAPI:
    """Construye y configura la instancia principal de FastAPI."""
    settings = get_settings()
    configure_logging(debug=settings.debug)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(TraceIdMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    @app.get("/health", tags=["Sistema"])
    def health_check() -> dict[str, str]:
        return {"status": "ok", "env": settings.app_env}

    api_prefix = "/api/v1"
    for router in (
        auth_router,
        catalogo_router,
        inventario_router,
        pedidos_router,
        reservas_router,
        reportes_router,
        tiempo_real_router,
    ):
        app.include_router(router, prefix=api_prefix)

    return app


app = create_app()
