"""Configuración SQLAlchemy 2.x dual (SQLite / PostgreSQL) y utilidades transaccionales."""

import uuid
from collections.abc import Generator
from datetime import UTC, datetime

from sqlalchemy import Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.core.config import get_settings

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Clase base declarativa con convención uniforme de nombres para Alembic."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def utc_now() -> datetime:
    """Retorna fecha y hora actual con zona horaria UTC."""
    return datetime.now(UTC)


def new_uuid() -> str:
    """Genera un UUID4 en formato string estándar de 36 caracteres."""
    return str(uuid.uuid4())


def create_db_engine(database_url: str) -> Engine:
    """Construye el Engine SQLAlchemy aplicando ajustes propios de SQLite o PostgreSQL."""
    is_sqlite = database_url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    engine = create_engine(
        database_url,
        connect_args=connect_args,
        pool_pre_ping=not is_sqlite,
    )

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


_settings = get_settings()
engine = create_db_engine(_settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Provee una sesión de base de datos por request HTTP."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def is_postgresql(db: Session) -> bool:
    """Indica si la sesión actual opera sobre PostgreSQL."""
    return db.bind is not None and db.bind.dialect.name == "postgresql"
