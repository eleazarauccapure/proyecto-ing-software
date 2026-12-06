"""Configuración de Alembic para migraciones duales SQLite / PostgreSQL."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from backend.core.config import get_settings
from backend.core.database import Base

# Importación explícita de modelos para registrar toda la metadata en Base.
from backend.modules.auditoria import models as _auditoria_models  # noqa: F401
from backend.modules.auth import models as _auth_models  # noqa: F401
from backend.modules.catalogo import models as _catalogo_models  # noqa: F401
from backend.modules.inventario import models as _inventario_models  # noqa: F401
from backend.modules.pedidos import models as _pedidos_models  # noqa: F401
from backend.modules.reservas import models as _reservas_models  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_database_url() -> str:
    """Obtiene la URL de base de datos priorizando configuración de entorno."""
    return config.get_main_option("sqlalchemy.url") or get_settings().database_url


def run_migrations_offline() -> None:
    """Ejecuta migraciones en modo offline generando SQL."""
    context.configure(
        url=get_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Ejecuta migraciones conectado al motor configurado."""
    section = config.get_section(config.config_ini_section, {})
    section["sqlalchemy.url"] = get_database_url()
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=connection.dialect.name == "sqlite",
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
