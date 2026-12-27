# Read-only database schema audit

This utility compares ORM metadata with database catalog metadata only. It
does not select patient/clinical rows and does not issue DDL or DML.

## PostgreSQL

Set SCHEMA_AUDIT_DATABASE_URL in the protected process environment on the
authorized machine. Prefer a dedicated PostgreSQL account with catalog
visibility and no write privileges. Do not paste credentials into chat,
commit them, or place the URL on a command line.

Run from the repository root:

    .\.venv\Scripts\python.exe scripts\audit_database_schema.py --schema public --output schema-audit-report.json

The tool starts a PostgreSQL read-only transaction before introspection and
never prints the URL or driver exception text. Exit codes: 0 = no detected
differences, 2 = differences found, 1 = audit failed.

Compared objects: tables, columns, SQL types, nullability, primary keys,
foreign keys, unique constraints, and indexes. Type-name differences can be
dialect-specific and require review; they are not automatic migration advice.

## Safety

- Use a dedicated read-only account with sufficient catalog permissions.
- Take and verify a restorable backup before planning any schema change.
- Review the report and migration manually; do not auto-generate production
  migrations from this report.
- Test proposed migrations against a restored copy first.
- This tool never migrates, stamps, seeds, or modifies the database.

SQLite is accepted only with the explicit --allow-sqlite-test flag and must be
used only against a disposable local database.
