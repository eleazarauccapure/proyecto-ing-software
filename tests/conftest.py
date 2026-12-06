"""Fixtures compartidas y aisladas (SQLite temporal por test) para integración y E2E."""

from collections.abc import AsyncIterator, Generator
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import pytest
from sqlalchemy.orm import Session, sessionmaker

from backend.core.database import Base, create_db_engine, get_db
from backend.core.enums import RolUsuario
from backend.core.security import create_access_token, hash_password
from backend.main import create_app
from backend.modules.auditoria import models as _auditoria_models  # noqa: F401
from backend.modules.auth.models import Usuario
from backend.modules.catalogo import models as _catalogo_models  # noqa: F401
from backend.modules.inventario import models as _inventario_models  # noqa: F401
from backend.modules.pedidos import models as _pedidos_models  # noqa: F401
from backend.modules.reservas import models as _reservas_models  # noqa: F401


@pytest.fixture
def db_session(tmp_path: Path) -> Generator[Session, None, None]:
    """Provee una sesión limpia sobre un archivo SQLite único por prueba."""
    db_file = tmp_path / "test_pizzeria.db"
    engine = create_db_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
    )
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def app_factory(db_session: Session):
    """Construye la app FastAPI inyectando la sesión de prueba aislada."""
    app = create_app()

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    return app


@asynccontextmanager
async def open_client(app) -> AsyncIterator[httpx.AsyncClient]:
    """Abre un AsyncClient ASGI determinista sin depender de puertos de red."""
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        yield client


def crear_usuario_y_headers(
    db: Session,
    *,
    nombre: str,
    email: str,
    rol: RolUsuario,
    password: str = "ClaveSegura123",
) -> tuple[Usuario, dict[str, str]]:
    """Crea un usuario directamente en BD y retorna sus cabeceras Bearer JWT."""
    usuario = Usuario(
        nombre=nombre,
        email=email.lower(),
        password_hash=hash_password(password),
        rol=rol,
        activo=True,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    token = create_access_token(usuario.id, rol)
    return usuario, {"Authorization": f"Bearer {token}"}
