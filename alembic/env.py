"""
Alembic environment configuration
"""
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import Base
from app.core.config import settings

# Import every ORM module explicitly so all mapped tables are registered in
# Base.metadata before Alembic compares or generates migrations. Importing
# model classes by stale aliases previously raised ImportError inside a broad
# try/except and silently omitted consent/training tables.
import app.models.patient  # noqa: F401
import app.models.clinical_data  # noqa: F401
import app.models.genomic_data  # noqa: F401
import app.models.imaging_data  # noqa: F401
import app.models.treatment_data  # noqa: F401
import app.models.lab_results  # noqa: F401
import app.models.quality_of_life  # noqa: F401
import app.models.user  # noqa: F401

import app.core.compliance.validation_documentation  # noqa: F401
import app.core.compliance.risk_management  # noqa: F401
import app.core.compliance.regulatory_tracking  # noqa: F401
import app.core.compliance.quality_assurance  # noqa: F401
import app.core.compliance.change_control  # noqa: F401
import app.core.compliance.software_lifecycle  # noqa: F401
import app.core.security.consent_manager  # noqa: F401
import app.services.training.training_system  # noqa: F401

# this is the Alembic Config object
config = context.config

# Override sqlalchemy.url with our settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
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
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

