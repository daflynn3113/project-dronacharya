from datetime import datetime, timezone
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
