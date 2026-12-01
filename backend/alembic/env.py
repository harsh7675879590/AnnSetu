"""Alembic migration environment configured for AnnSetu + PostGIS."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
from app.database.base import Base

# Import all ORM models so Base.metadata discovers every table
from app.database import audit as _audit_models  # noqa: F401
from app.modules.ai_engine import models as _ai_models  # noqa: F401
from app.modules.donations import models as _donation_models  # noqa: F401
from app.modules.inventory import models as _inventory_models  # noqa: F401
from app.modules.marketplace import models as _marketplace_models  # noqa: F401
from app.modules.orders import models as _order_models  # noqa: F401
from app.modules.payments import models as _payment_models  # noqa: F401
from app.modules.sellers import models as _seller_models  # noqa: F401
from app.modules.users import models as _user_models  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

POSTGIS_TABLES = {"spatial_ref_sys", "geometry_columns", "geography_columns"}


def include_object(object_, name, type_, reflected, compare_to):
    """Exclude PostGIS extension system tables from autogenerate diffs."""
    if type_ == "table" and name in POSTGIS_TABLES:
        return False
    return True


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_object=include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
