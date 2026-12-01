from pathlib import Path
from app.db.seed_data import INITIAL_ORGANIZATIONS, INITIAL_PROGRAMS, INITIAL_VEDIC_CORPUS


def test_schema_sql_enforces_tuition_free_and_all_tables():
    """TC-REG-001: Verifies Cloud SQL schema.sql contains all 12 core tables and tuition-free CHECK constraints."""
    schema_file = Path("backend/app/db/schema.sql")
    assert schema_file.exists(), "schema.sql must exist in backend/app/db/"
    sql = schema_file.read_text(encoding="utf-8")

    expected_tables = [
        "organizations",
        "country_k12_frameworks",
        "users",
        "parent_student_links",
        "academic_programs",
        "courses",
        "scholarships",
        "scholarship_pool_ledger",
        "term_enrollments",
        "iks_scripture_verses",
        "proctored_exam_sessions",
        "learner_competency_badges",
    ]
    for table in expected_tables:
        assert f"CREATE TABLE IF NOT EXISTS {table}" in sql

    assert "CHECK (is_tuition_free = TRUE)" in sql
    assert "VECTOR(768)" in sql


def test_seed_data_covers_k12_degrees_and_iks():
    """Verifies initial seed data includes Public Free Campus, K-12, UG Tech/Non-Tech, and IKS Sanskrit/Vedic Math."""
    assert INITIAL_ORGANIZATIONS[0]["org_type"] == "PUBLIC_FREE"
    levels = {p["education_level"] for p in INITIAL_PROGRAMS}
    assert {"K12_SECONDARY", "UG_TECHNICAL", "UG_NON_TECHNICAL", "IKS_CLASSICAL"}.issubset(levels)
    assert all(p["is_tuition_free"] is True for p in INITIAL_PROGRAMS)

    traditions = {v["tradition"] for v in INITIAL_VEDIC_CORPUS}
    assert "RIG_VEDA" in traditions
    assert "VEDIC_MATH" in traditions
