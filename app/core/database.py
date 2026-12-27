"""
Database configuration and session management.

Supports an optional read replica (DATABASE_READ_REPLICA_URL) for production:
read-only queries (e.g. dashboard stats, reports) use the replica when configured.
"""
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Generator

from app.core.config import settings

# Database engine (PostgreSQL or SQLite)
if settings.USE_SQLITE:
    # SQLite engine (no connection pooling needed)
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},  # SQLite requires this for multi-threading
        echo=settings.DEBUG,
    )
else:
    # PostgreSQL engine with optimized connection pooling
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_size=20,  # Increased from 10
        max_overflow=40,  # Increased from 20
        pool_recycle=3600,  # Recycle connections after 1 hour
        pool_timeout=30,  # Timeout for getting connection from pool
        echo=settings.DEBUG,
        connect_args={
            "connect_timeout": 10,
            "application_name": "inescape_api",
        },
    )

# Session factory (primary, read-write)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Read replica: separate engine and session for read-only queries (production)
# When DATABASE_READ_REPLICA_URL is set (PostgreSQL only), use it for reports/dashboard.
read_engine = None
SessionLocalRead = SessionLocal  # default: use primary for reads

if not settings.USE_SQLITE and getattr(settings, "DATABASE_READ_REPLICA_URL", None):
    _replica_url = settings.DATABASE_READ_REPLICA_URL
    if _replica_url:
        read_engine = create_engine(
            _replica_url,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            pool_recycle=3600,
            pool_timeout=30,
            echo=settings.DEBUG,
            connect_args={
                "connect_timeout": 10,
                "application_name": "inescape_api_read",
            },
        )
        SessionLocalRead = sessionmaker(autocommit=False, autoflush=False, bind=read_engine)

# Base class for models
Base = declarative_base()


def get_db() -> Generator:
    """Dependency for getting database session (primary, read-write)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        try:
            db.close()
        except Exception:
            pass


def get_read_db() -> Generator:
    """Dependency for read-only database session (uses replica when DATABASE_READ_REPLICA_URL is set)."""
    db = SessionLocalRead()
    try:
        if not settings.USE_SQLITE:
            timeout_sec = getattr(settings, "QUERY_TIMEOUT_SECONDS", 30)
            try:
                db.execute(text(f"SET statement_timeout = '{timeout_sec}s'"))
            except Exception:
                pass
        yield db
    finally:
        try:
            db.close()
        except Exception:
            pass


def _is_local_sqlite_environment(use_sqlite: bool, environment: str) -> bool:
    """Return true only for explicitly non-production local SQLite environments."""
    return bool(use_sqlite) and str(environment).strip().lower() in {"development", "dev", "test"}


def _should_auto_create_schema(enabled: bool, use_sqlite: bool, environment: str) -> bool:
    return bool(enabled) and _is_local_sqlite_environment(use_sqlite, environment)


def _should_auto_seed_data(
    seed_enabled: bool, schema_enabled: bool, use_sqlite: bool, environment: str
) -> bool:
    return bool(seed_enabled) and bool(schema_enabled) and _is_local_sqlite_environment(use_sqlite, environment)


async def init_db():
    """Check database connectivity; schema and synthetic data changes are opt-in local-dev only."""
    import logging
    from sqlalchemy.exc import OperationalError

    logger = logging.getLogger(__name__)

    try:
        # Register every mapped table before optional local schema creation.
        import app.models  # noqa: F401
        import app.core.compliance.validation_documentation  # noqa: F401
        import app.core.compliance.risk_management  # noqa: F401
        import app.core.compliance.regulatory_tracking  # noqa: F401
        import app.core.compliance.quality_assurance  # noqa: F401
        import app.core.compliance.change_control  # noqa: F401
        import app.core.compliance.software_lifecycle  # noqa: F401
        import app.core.security.consent_manager  # noqa: F401
        import app.services.training.training_system  # noqa: F401

        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except Exception as conn_err:
            logger.warning("Database connectivity check failed: %s", conn_err)
            return

        can_create = _should_auto_create_schema(
            settings.AUTO_CREATE_SCHEMA, settings.USE_SQLITE, settings.ENVIRONMENT
        )
        if can_create:
            Base.metadata.create_all(bind=engine)
            logger.info("Local SQLite schema initialized (AUTO_CREATE_SCHEMA enabled).")
        elif settings.AUTO_CREATE_SCHEMA:
            logger.error(
                "Refusing automatic schema creation outside local SQLite development/test. "
                "Use the reviewed Alembic migration workflow instead."
            )
        else:
            logger.info("Automatic schema creation disabled; manage schema with Alembic migrations.")

        can_seed = _should_auto_seed_data(
            settings.AUTO_SEED_SYNTHETIC_DATA,
            settings.AUTO_CREATE_SCHEMA,
            settings.USE_SQLITE,
            settings.ENVIRONMENT,
        )
        if can_seed:
            import threading
            seed_thread = threading.Thread(
                target=_auto_seed_data_if_empty_sync,
                daemon=True,
                name="AutoSeedSyntheticDevelopmentData",
            )
            seed_thread.start()
            logger.info("Synthetic data seeding explicitly enabled for local SQLite development.")
        elif settings.AUTO_SEED_SYNTHETIC_DATA:
            logger.error(
                "Refusing automatic synthetic-data seeding: it requires local SQLite "
                "development/test and AUTO_CREATE_SCHEMA=True."
            )
        else:
            logger.info("Automatic synthetic-data seeding disabled.")
    except OperationalError as exc:
        logger.warning("Database connection failed: %s", exc)
    except Exception as exc:
        logger.exception("Database initialization check failed: %s", exc)


def _auto_seed_data_if_empty_sync():
    """Generate synthetic data only in an explicitly opted-in, empty dev database.

    This function never restores snapshots, deletes rows, or mixes synthetic
    records into a database that already contains patient or imaging records.
    """
    import logging
    from app.models.patient import Patient
    from app.models.imaging_data import ImagingData
    from app.services.synthetic_data_generator import EsophagealCancerSyntheticData

    logger = logging.getLogger(__name__)
    db = None
    try:
        db = SessionLocal()
        patient_count = db.query(Patient).count()
        mri_count = db.query(ImagingData).filter(ImagingData.imaging_modality == "MRI").count()

        if patient_count != 0 or mri_count != 0:
            logger.info(
                "Synthetic seeding skipped: database is not empty (%s patients, %s MRI images).",
                patient_count,
                mri_count,
            )
            return

        logger.info("Generating synthetic sample data in an empty local development database.")
        generator = EsophagealCancerSyntheticData(seed=42)
        dataset = generator.generate_all_data(n_patients=50, cancer_ratio=0.4)
        generator.save_to_database(dataset, db)
        db.commit()
        logger.info("Synthetic development sample generated successfully.")
    except Exception as exc:
        if db is not None:
            db.rollback()
        logger.exception("Opt-in synthetic development seeding failed: %s", exc)
    finally:
        if db is not None:
            db.close()
