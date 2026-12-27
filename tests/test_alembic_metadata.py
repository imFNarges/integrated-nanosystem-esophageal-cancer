"""Guard the Alembic metadata imports against silently omitted ORM tables."""

from app.core.database import Base


def test_all_orm_tables_are_registered_for_alembic() -> None:
    # Import the same modules explicitly listed in alembic/env.py.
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

    expected = {
        "patients", "clinical_data", "genomic_data", "imaging_data",
        "treatment_data", "lab_results", "quality_of_life", "users",
        "patient_consents", "training_modules", "training_enrollments",
        "training_quizzes", "validation_protocols", "validation_test_cases",
        "validation_executions", "validation_results", "risks", "risk_controls",
        "regulatory_submissions", "regulatory_requirements", "regulatory_documents",
        "qa_documents", "quality_audits", "corrective_actions",
        "non_conformances", "change_requests", "change_approvals",
        "change_test_results", "device_history_records", "software_items",
        "software_requirements", "software_design_docs", "software_test_docs",
    }

    assert set(Base.metadata.tables) == expected
