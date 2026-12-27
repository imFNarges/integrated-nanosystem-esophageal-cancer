"""Safety gates for automatic database lifecycle operations."""

from app.core.database import (
    _is_local_sqlite_environment,
    _should_auto_create_schema,
    _should_auto_seed_data,
)


def test_production_never_qualifies_as_local_sqlite() -> None:
    assert not _is_local_sqlite_environment(True, "production")
    assert not _is_local_sqlite_environment(True, "prod")
    assert not _is_local_sqlite_environment(False, "development")


def test_schema_creation_is_disabled_by_default_and_requires_local_sqlite() -> None:
    assert not _should_auto_create_schema(False, True, "development")
    assert _should_auto_create_schema(True, True, "development")
    assert not _should_auto_create_schema(True, False, "development")
    assert not _should_auto_create_schema(True, True, "production")


def test_synthetic_seeding_requires_two_explicit_opt_ins() -> None:
    assert not _should_auto_seed_data(False, True, True, "development")
    assert not _should_auto_seed_data(True, False, True, "development")
    assert _should_auto_seed_data(True, True, True, "development")
    assert not _should_auto_seed_data(True, True, True, "production")
    assert not _should_auto_seed_data(True, True, False, "development")
