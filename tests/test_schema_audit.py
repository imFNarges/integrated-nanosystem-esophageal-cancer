from sqlalchemy import Column, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import declarative_base

from scripts.audit_database_schema import compare_schema


def test_schema_audit_passes_for_matching_disposable_sqlite_schema():
    Base = declarative_base()

    class Parent(Base):
        __tablename__ = "parents"
        id = Column(Integer, primary_key=True)

    class Child(Base):
        __tablename__ = "children"
        id = Column(Integer, primary_key=True)
        parent_id = Column(Integer, ForeignKey("parents.id", ondelete="CASCADE"), nullable=False)
        label = Column(String(40), nullable=False)

    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with engine.connect() as connection:
            report = compare_schema(connection, metadata=Base.metadata, schema=None)
        assert report["has_differences"] is False
        assert report["orm_table_count"] == 2
        assert report["database_table_count"] == 2
    finally:
        engine.dispose()


def test_schema_audit_reports_missing_column():
    Expected = declarative_base()
    Actual = declarative_base()

    class ExpectedRecord(Expected):
        __tablename__ = "records"
        id = Column(Integer, primary_key=True)
        required_value = Column(String(30), nullable=False)

    class ActualRecord(Actual):
        __tablename__ = "records"
        id = Column(Integer, primary_key=True)

    engine = create_engine("sqlite://")
    try:
        Actual.metadata.create_all(engine)
        with engine.connect() as connection:
            report = compare_schema(connection, metadata=Expected.metadata, schema=None)
        assert report["has_differences"] is True
        assert report["tables"]["records"]["missing_columns"] == ["required_value"]
    finally:
        engine.dispose()
