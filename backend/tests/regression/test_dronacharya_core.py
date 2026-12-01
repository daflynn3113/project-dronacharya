import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app, ACTIVE_EXAM_SESSIONS, USER_ACTIVE_EXAMS
from app.services.core_engines import (
    resolve_k12_grade_profile,
    evaluate_scholarship_eligibility,
    calculate_scholarship_pool_contribution,
)


@pytest.mark.parametrize("country,grade_level,expected_label,expected_board", [
    ("IN", 10, "Class 10", "NCERT_NEP2020"),
    ("US", 10, "10th Grade", "US_COMMON_CORE"),
    ("GB", 10, "Year 11", "UK_NATIONAL"),
    ("AU", 10, "Year 10", "AU_ACARA"),
])
def test_k12_country_framework_mapping(country, grade_level, expected_label, expected_board):
    profile = resolve_k12_grade_profile(country_code=country, universal_grade_level=grade_level)
    assert profile["local_grade_label"] == expected_label
    assert profile["board_code"] == expected_board
    assert profile["tuition_fee_usd"] == 0.00


@pytest.mark.parametrize("current_status,cgpa,expected_next_status,expected_waiver", [
    ("ACTIVE", 3.84, "ACTIVE", 100),
    ("ACTIVE", 2.00, "ACTIVE", 100),
    ("ACTIVE", 1.99, "PROBATION", 100),
    ("PROBATION", 1.95, "REVOKED", 0),
    ("PROBATION", 2.15, "ACTIVE", 100),
])
def test_scholarship_cgpa_renewal_engine(current_status, cgpa, expected_next_status, expected_waiver):
    result = evaluate_scholarship_eligibility(current_status=current_status, cumulative_gpa=cgpa)
    assert result["status"] == expected_next_status
    assert result["waiver_percentage"] == expected_waiver


def test_scholarship_pool_cross_subsidy():
    assert calculate_scholarship_pool_contribution(1000.00) == 250.00


@pytest.mark.asyncio
async def test_exam_honor_code_proctoring_and_ai_lockout():
    ACTIVE_EXAM_SESSIONS.clear()
    USER_ACTIVE_EXAMS.clear()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        fail_resp = await client.post(
            "/api/v1/exams/start",
            json={"student_id": "stu-001", "course_id": "cs-101", "honor_code_accepted": False},
        )
        assert fail_resp.status_code == 400
        assert fail_resp.json()["detail"]["error_code"] == "HONOR_CODE_REQUIRED"

        start_resp = await client.post(
            "/api/v1/exams/start",
            json={"student_id": "stu-001", "course_id": "cs-101", "honor_code_accepted": True},
        )
        assert start_resp.status_code == 201
        session_id = start_resp.json()["session_id"]

        ai_resp = await client.post(
            "/api/v1/ai/tutor/ask",
            headers={"x-student-id": "stu-001"},
            json={"course_id": "cs-101", "question": "Give me the exam answer"},
        )
        assert ai_resp.status_code == 403
        assert ai_resp.json()["detail"]["error_code"] == "AI_LOCKED_DURING_EXAM"

        tel_resp = await client.post(
            f"/api/v1/exams/{session_id}/telemetry",
            json={"events": ["MULTIPLE_FACES", "TAB_SWITCH"]},
        )
        assert tel_resp.status_code == 200
        assert tel_resp.json()["integrity_score"] == 60.0
        assert tel_resp.json()["status"] == "FLAGGED_REVIEW"


@pytest.mark.asyncio
async def test_sanskrit_rig_veda_verse_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/iks/verses/RV.1.1.1")
    assert resp.status_code == 200
    data = resp.json()
    assert data["chandas_meter"] == "Gayatri"
    assert "अग्निमीळे" in data["devanagari_text"]
    assert "agnimīḷe" in data["iast_transliteration"]


@pytest.mark.parametrize("birth_year,target_grade_level,country_code", [
    (2016, 4, "IN"),
    (1990, 10, "IN"),
    (1955, 1, "GB"),
    (1978, 12, "AU"),
])
@pytest.mark.asyncio
async def test_age_agnostic_k12_enrollment(birth_year, target_grade_level, country_code):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/k12/enroll",
            json={
                "birth_year": birth_year,
                "universal_grade_level": target_grade_level,
                "country_code": country_code,
            },
        )
    assert resp.status_code == 201
    assert resp.json()["enrollment_status"] == "ACTIVE"
    assert resp.json()["ad_tracking_enabled"] is False
