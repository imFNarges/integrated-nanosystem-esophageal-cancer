"""Read-only ORM/database schema comparison; never reads application rows or writes."""
from __future__ import annotations
import argparse, json, os, sys
from pathlib import Path
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core.database import Base
import app.models.patient  # noqa
import app.models.clinical_data  # noqa
import app.models.genomic_data  # noqa
import app.models.imaging_data  # noqa
import app.models.treatment_data  # noqa
import app.models.lab_results  # noqa
import app.models.quality_of_life  # noqa
import app.models.user  # noqa
import app.core.compliance.validation_documentation  # noqa
import app.core.compliance.risk_management  # noqa
import app.core.compliance.regulatory_tracking  # noqa
import app.core.compliance.quality_assurance  # noqa
import app.core.compliance.change_control  # noqa
import app.core.compliance.software_lifecycle  # noqa
import app.core.security.consent_manager  # noqa
import app.services.training.training_system  # noqa

def _meta(metadata, schema):
    result = {}
    for table in metadata.tables.values():
        if table.schema not in (None, schema):
            continue
        if table.schema is None and schema not in (None, "public"):
            continue
        fks = []
        for fk in table.foreign_key_constraints:
            els = list(fk.elements)
            fks.append((tuple(e.parent.name for e in els), els[0].column.table.schema,
                        els[0].column.table.name, tuple(e.column.name for e in els),
                        fk.onupdate, fk.ondelete))
        result[table.name] = {
            "columns": {c.name: {"type": str(c.type), "nullable": bool(c.nullable),
                                  "primary_key": bool(c.primary_key)} for c in table.columns},
            "pk": tuple(c.name for c in table.primary_key.columns),
            "fks": sorted(fks),
            "uniques": sorted(tuple(c.name for c in x.columns) for x in table.constraints
                              if x.__class__.__name__ == "UniqueConstraint"),
            "indexes": sorted((tuple(c.name for c in x.columns), bool(x.unique), None)
                              for x in table.indexes),
        }
    return result

def _fk(x, default_schema=None):
    options = x.get("options") or {}
    referred_schema = x.get("referred_schema")
    if referred_schema == default_schema:
        referred_schema = None
    return (tuple(x.get("constrained_columns") or ()), referred_schema,
            x.get("referred_table"), tuple(x.get("referred_columns") or ()),
            x.get("onupdate") or options.get("onupdate"),
            x.get("ondelete") or options.get("ondelete"))

def compare_schema(connection, metadata=Base.metadata, schema="public"):
    insp, expected = inspect(connection), _meta(metadata, schema)
    actual_names, expected_names = set(insp.get_table_names(schema=schema)), set(expected)
    out = {"schema": schema, "orm_table_count": len(expected_names),
           "database_table_count": len(actual_names),
           "missing_tables": sorted(expected_names-actual_names),
           "extra_tables": sorted(actual_names-expected_names), "tables": {}}
    for name in sorted(expected_names & actual_names):
        e = expected[name]
        pk = insp.get_pk_constraint(name, schema=schema) or {}
        actual_pk = tuple(pk.get("constrained_columns") or ())
        ac = {}
        for c in insp.get_columns(name, schema=schema):
            ac[c["name"]] = {"type": str(c["type"]), "nullable": bool(c.get("nullable", True)),
                             "primary_key": c["name"] in actual_pk}
        ec = e["columns"]
        changed = {}
        for col in sorted(set(ec) & set(ac)):
            diff = {k: {"orm": ec[col][k], "database": ac[col][k]}
                    for k in ("type", "nullable", "primary_key") if ec[col][k] != ac[col][k]}
            if diff: changed[col] = diff
        af = sorted(_fk(x, schema) for x in insp.get_foreign_keys(name, schema=schema))
        au = sorted(tuple(x.get("column_names") or ()) for x in insp.get_unique_constraints(name, schema=schema))
        ai = sorted((tuple(x.get("column_names") or ()), bool(x.get("unique")),
                     json.dumps(x.get("dialect_options"), sort_keys=True, default=str)
                     if x.get("dialect_options") else None)
                    for x in insp.get_indexes(name, schema=schema))
        aslist = lambda seq: [list(x) for x in seq]
        out["tables"][name] = {
            "missing_columns": sorted(set(ec)-set(ac)), "extra_columns": sorted(set(ac)-set(ec)),
            "changed_columns": changed,
            "primary_key": None if e["pk"] == actual_pk else {"orm": list(e["pk"]), "database": list(actual_pk)},
            "missing_foreign_keys": aslist(sorted(set(e["fks"])-set(af))),
            "extra_foreign_keys": aslist(sorted(set(af)-set(e["fks"]))),
            "missing_unique_constraints": aslist(sorted(set(e["uniques"])-set(au))),
            "extra_unique_constraints": aslist(sorted(set(au)-set(e["uniques"]))),
            "missing_indexes": aslist(sorted(set(e["indexes"])-set(ai))),
            "extra_indexes": aslist(sorted(set(ai)-set(e["indexes"]))),
        }
    out["has_differences"] = bool(out["missing_tables"] or out["extra_tables"] or any(
        any(v for v in d.values()) for d in out["tables"].values()))
    return out

def main():
    p = argparse.ArgumentParser(description="Read-only database schema audit")
    p.add_argument("--schema", default="public")
    p.add_argument("--output", help="Optional JSON report path")
    p.add_argument("--allow-sqlite-test", action="store_true",
                   help="Permit SQLite only for disposable tests")
    a = p.parse_args()
    raw = os.environ.get("SCHEMA_AUDIT_DATABASE_URL")
    if not raw: p.error("Set SCHEMA_AUDIT_DATABASE_URL in the protected process environment")
    url = make_url(raw)
    backend = url.get_backend_name()
    if backend != "postgresql" and not (backend == "sqlite" and a.allow_sqlite_test):
        p.error("PostgreSQL required; SQLite requires --allow-sqlite-test")
    schema = a.schema
    if backend == "sqlite" and schema == "public":
        schema = None
    engine = create_engine(url, pool_pre_ping=True,
        connect_args={"connect_timeout": 10} if backend == "postgresql" else {})
    try:
        with engine.connect() as conn:
            if backend == "postgresql":
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            report = compare_schema(conn, schema=schema)
        payload = json.dumps(report, indent=2, default=str)
        if a.output:
            Path(a.output).write_text(payload + "\n", encoding="utf-8")
            print("Schema audit report written.")
        else: print(payload)
        return 2 if report["has_differences"] else 0
    except Exception as exc:
        print("Schema audit failed (" + type(exc).__name__ + "); connection details suppressed.", file=sys.stderr)
        return 1
    finally: engine.dispose()

if __name__ == "__main__":
    raise SystemExit(main())
