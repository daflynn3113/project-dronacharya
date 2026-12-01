import os
from pathlib import Path

# 1. Create empty package markers
for pkg in [
    "backend/app/__init__.py",
    "backend/app/services/__init__.py",
    "backend/tests/__init__.py",
    "backend/tests/regression/__init__.py",
]:
    p = Path(pkg)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("", encoding="utf-8")

# 2. Write backend/app/services/core_engines.py
Path("backend/app/services/core_engines.py").write_text(
'''from datetime import datetime, timezone
from typing import Dict, Any, List

K12_COUNTRY_FRAMEWORKS: Dict[str, Dict[str, Any]] = {
    "IN": {
        "board_code": "NCERT_NEP2020",
        "academic_year_start_month": 4,
        "grading_scale": "PERCENTAGE",
        "label_fn": lambda lvl: f"Class {lvl}",
        "stage_fn": lambda lvl: (
            "Foundational/Preparatory (NEP 2020)" if lvl <= 5
            else "Middle Stage (NEP 2020)" if lvl <= 8
            else "Secondary Stage (NEP 2020)"
        ),
    },
    "US": {
        "board_code": "US_COMMON_CORE",
        "academic_year_start_month": 9,
        "grading_scale": "GPA_4_0",
        "label_fn": lambda lvl: f"{lvl}th Grade" if lvl >= 4 else f"Grade {lvl}",
        "stage_fn": lambda lvl: (
            "Elementary School" if lvl <= 5
            else "Middle School" if lvl <= 8
            else "High School"
        ),
    },
    "GB": {
        "board_code": "UK_NATIONAL",
        "academic_year_start_month": 9,
        "grading_scale": "UK_9_1",
        "label_fn": lambda lvl: f"Year {lvl + 1}",
        "stage_fn": lambda lvl: (
            "Key Stage 1-2" if lvl <= 5
            else "Key Stage 3" if lvl <= 8
            else "Key Stage 4 (GCSE)" if lvl <= 10
            else "Key Stage 5 (A-Levels)"
        ),
    },
    "AU": {
        "board_code": "AU_ACARA",
        "academic_year_start_month": 1,
        "grading_scale": "LETTER_A_F",
        "label_fn": lambda lvl: f"Year {lvl}",
        "stage_fn": lambda lvl: (
            "Primary School (ACARA)" if lvl <= 6
            else "Secondary School (ACARA)" if lvl <= 10
            else "Senior Secondary (Years 11-12)"
        ),
    },
}


def resolve_k12_grade_profile(country_code: str, universal_grade_level: int) -> Dict[str, Any]:
    if not (1 <= universal_grade_level <= 12):
        raise ValueError("universal_grade_level must be between 1 and 12.")

    code = country_code.upper()
    framework = K12_COUNTRY_FRAMEWORKS.get(code, {
        "board_code": "GLOBAL_OPEN_K12",
        "academic_year_start_month": 9,
        "grading_scale": "PERCENTAGE",
        "label_fn": lambda lvl: f"Grade {lvl}",
        "stage_fn": lambda lvl: "Global Open K-12",
    })

    return {
        "country_code": code,
        "universal_grade_level": universal_grade_level,
        "board_code": framework["board_code"],
        "local_grade_label": framework["label_fn"](universal_grade_level),
        "school_stage_name": framework["stage_fn"](universal_grade_level),
        "academic_year_start_month": framework["academic_year_start_month"],
        "grading_scale": framework["grading_scale"],
        "tuition_fee_usd": 0.00,
    }


def evaluate_scholarship_eligibility(
    current_status: str,
    cumulative_gpa: float,
    min_required_gpa: float = 2.00,
) -> Dict[str, Any]:
    if cumulative_gpa >= min_required_gpa:
        return {
            "status": "ACTIVE",
            "waiver_percentage": 100,
            "reason": f"CGPA {cumulative_gpa:.2f} meets/exceeds {min_required_gpa:.2f} threshold.",
        }

    if current_status == "ACTIVE":
        return {
            "status": "PROBATION",
            "waiver_percentage": 100,
            "reason": f"CGPA {cumulative_gpa:.2f} dropped below {min_required_gpa:.2f}. Grace probation term granted.",
        }

    return {
        "status": "REVOKED",
        "waiver_percentage": 0,
        "reason": f"CGPA {cumulative_gpa:.2f} remained below {min_required_gpa:.2f} after probation term.",
    }


def calculate_scholarship_pool_contribution(net_revenue_usd: float, allocation_pct: float = 0.25) -> float:
    if net_revenue_usd < 0:
        raise ValueError("Net revenue cannot be negative.")
    return round(net_revenue_usd * allocation_pct, 2)


ANOMALY_PENALTIES: Dict[str, float] = {
    "NO_FACE_DETECTED": 10.0,
    "MULTIPLE_FACES": 25.0,
    "TAB_SWITCH": 15.0,
    "GAZE_AWAY_5S": 5.0,
}


def evaluate_proctoring_telemetry(current_score: float, events: List[str]) -> Dict[str, Any]:
    deduction = sum(ANOMALY_PENALTIES.get(evt, 0.0) for evt in events)
    new_score = max(0.0, round(current_score - deduction, 2))
    status = "FLAGGED_REVIEW" if new_score < 70.0 else "IN_PROGRESS"
    return {
        "integrity_score": new_score,
        "status": status,
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
''',
    encoding="utf-8",
)

# 3. Write backend/app/main.py
Path("backend/app/main.py").write_text(
'''from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from uuid import uuid4
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field

from app.services.core_engines import (
    resolve_k12_grade_profile,
    evaluate_scholarship_eligibility,
    calculate_scholarship_pool_contribution,
    evaluate_proctoring_telemetry,
)

app = FastAPI(
    title="Project Dronacharya API",
    description="Proprietary Global Tuition-Free LMS, Country K-12, IKS & AI Tutoring API",
    version="1.0.0",
)

ACTIVE_EXAM_SESSIONS: Dict[str, Dict[str, Any]] = {}
USER_ACTIVE_EXAMS: Dict[str, str] = {}


class K12EnrollRequest(BaseModel):
    birth_year: int = Field(..., description="Used solely for minor safety (<18); never blocks enrollment")
    universal_grade_level: int = Field(..., ge=1, le=12)
    country_code: str = Field(..., min_length=2, max_length=2)


class ExamStartRequest(BaseModel):
    student_id: str
    course_id: str
    honor_code_accepted: bool


class TelemetryRequest(BaseModel):
    events: List[str]


class AITutorRequest(BaseModel):
    course_id: str
    verse_id: Optional[str] = None
    question: str
    language: str = "en"


@app.get("/health")
async def health_check():
    return {"status": "healthy", "platform": "Project Dronacharya", "tuition_free": True}


@app.post("/api/v1/k12/enroll", status_code=201)
async def enroll_k12_open_schooling(payload: K12EnrollRequest):
    current_year = datetime.now(timezone.utc).year
    is_minor = (current_year - payload.birth_year) < 18
    profile = resolve_k12_grade_profile(payload.country_code, payload.universal_grade_level)
    return {
        "enrollment_status": "ACTIVE",
        "is_minor_safety_mode": is_minor,
        "ad_tracking_enabled": False,
        **profile,
    }


@app.post("/api/v1/exams/start", status_code=201)
async def start_proctored_exam(payload: ExamStartRequest):
    if not payload.honor_code_accepted:
        raise HTTPException(
            status_code=400,
            detail={"error_code": "HONOR_CODE_REQUIRED", "message": "Academic Honor Code must be accepted."},
        )
    session_id = str(uuid4())
    session = {
        "session_id": session_id,
        "student_id": payload.student_id,
        "course_id": payload.course_id,
        "honor_code_accepted_at": datetime.now(timezone.utc).isoformat(),
        "integrity_score": 100.0,
        "status": "IN_PROGRESS",
    }
    ACTIVE_EXAM_SESSIONS[session_id] = session
    USER_ACTIVE_EXAMS[payload.student_id] = session_id
    return session


@app.post("/api/v1/exams/{session_id}/telemetry")
async def record_proctoring_telemetry(session_id: str, payload: TelemetryRequest):
    session = ACTIVE_EXAM_SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Exam session not found")

    updated = evaluate_proctoring_telemetry(session["integrity_score"], payload.events)
    session["integrity_score"] = updated["integrity_score"]
    session["status"] = updated["status"]
    return session


@app.get("/api/v1/exams/{session_id}")
async def get_exam_session(session_id: str):
    session = ACTIVE_EXAM_SESSIONS.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Exam session not found")
    return session


@app.post("/api/v1/ai/tutor/ask")
async def ask_dronacharya_ai(
    payload: AITutorRequest,
    x_student_id: str = Header(default="anonymous-student"),
):
    active_exam = USER_ACTIVE_EXAMS.get(x_student_id)
    if active_exam and ACTIVE_EXAM_SESSIONS.get(active_exam, {}).get("status") == "IN_PROGRESS":
        raise HTTPException(
            status_code=403,
            detail={
                "error_code": "AI_LOCKED_DURING_EXAM",
                "message": "Dronacharya AI Tutor is locked while an exam is in progress.",
            },
        )
    return {
        "tutor": "Dronacharya AI (Socratic Mode)",
        "language": payload.language,
        "guidance": f"Let us break down your question step-by-step based on the course syllabus: {payload.question}",
    }


@app.get("/api/v1/iks/verses/RV.1.1.1")
async def get_sample_vedic_verse():
    return {
        "reference_code": "RV.1.1.1",
        "tradition": "RIG_VEDA",
        "chandas_meter": "Gayatri",
        "devanagari_text": "अग्निमीळे पुरोहितं यज्ञस्य देवमृत्विजम् । होतारं रत्नधातमम् ॥",
        "iast_transliteration": "agnimīḷe purohitaṃ yajñasya devamṛtvijam | hotāraṃ ratnadhātamam ||",
        "padapatha_sandhi_split": ["अग्निम्", "ईळे", "पुरः-हितम्", "यज्ञस्य", "देवम्", "ऋत्विजम्", "होतारम्", "रत्न-धातमम्"],
        "translations": {
            "en": "I laud Agni, the chosen Priest, God, minister of sacrifice, the hotar, lavishest of wealth.",
            "hi": "मैं यज्ञ के पुरोहित, प्रकाशमान देव, ऋत्विज, होता और रत्नों को धारण करने वाले अग्नि की स्तुति करता हूँ।",
        },
    }
''',
    encoding="utf-8",
)

# 4. Write backend/tests/regression/test_dronacharya_core.py
