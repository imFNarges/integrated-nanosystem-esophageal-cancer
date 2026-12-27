# Database migrations

## Current baseline

`0b98de79314a_create_initial_inescape_schema.py` is the first Alembic revision. It captures the current SQLAlchemy metadata for 33 application tables, including patient, clinical, genomic, imaging, treatment, laboratory, consent, user, training, and compliance tables.

This revision is intended to initialize a **new, empty database**. It is not evidence that an existing operational database has the same schema. The repository checkout inspected while preparing this revision had no configured PostgreSQL connection; its default local SQLite database was absent/empty. No production database was migrated or modified.

## New database

Configure the target database through the application settings/environment (`USE_SQLITE`, `SQLITE_DB_PATH`, or the `POSTGRES_*` settings), then run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
.\.venv\Scripts\python.exe -m alembic -c alembic.ini check
```

For a PostgreSQL target, set `USE_SQLITE=False` and provide the correct `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` through a protected environment/secret store. Do not commit credentials.

## Existing database (important)

Do **not** run `upgrade head` against an existing, unversioned database until its schema has been inspected and backed up. This initial revision creates tables and is not a data-preserving reconciliation migration.

1. Take and verify a restorable database backup.
2. Inspect the live database's schemas, columns, data types, nullability, primary/foreign keys, unique constraints, indexes, and existing Alembic version.
3. Compare that inspection with the ORM metadata and this revision.
4. If and only if the existing schema is proven equivalent, record the baseline with `alembic stamp 0b98de79314a`; otherwise author a separate, reviewed migration that transforms the actual schema without dropping or overwriting data.
5. Test the migration against a restored copy before scheduling production rollout.

Never use the test SQLite database as a production source of truth.

## Validation performed for this revision

- Fresh disposable SQLite database: upgrade to `0b98de79314a` succeeded.
- Alembic `check`: no pending upgrade operations.
- Schema inspection: 33 application tables, 24 foreign-key constraints, and 49 indexes.
- Downgrade on the disposable database succeeded.
- Full automated suite: 193 passed, 2 skipped.

These checks validate the migration against the current ORM metadata, not against an unavailable operational database.
