import os
from typing import Dict
from fastapi import FastAPI, HTTPException, status
from google import genai
from pydantic import BaseModel, Field


class TutorPromptRequest(BaseModel):
    student_id: str
    active_proctored_exam: bool = False
    question: str = Field(..., min_length=3)
    socratic_mode: bool = True


class CoursewareGenerationRequest(BaseModel):
    curriculum_track: str
    topic: str
    sanskrit_term_iast: str = "Agniḥ"
    sanskrit_term_devanagari: str = "अग्निः"


app = FastAPI(title="Dronacharya Socratic AI & Courseware Engine")


def get_gemini_client() -> genai.Client:
    return genai.Client(
        vertexai=True,
        project=os.getenv("GCP_PROJECT_ID", "dronacharya-prod"),
        location=os.getenv("GCP_LOCATION", "asia-south1"),
    )


def enforce_proctoring_lockout(student_id: str, active_proctored_exam: bool) -> None:
    if active_proctored_exam:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                f"AI Tutor locked for student '{student_id}' during an active "
                "browser-proctored exam session."
            ),
        )


@app.post("/api/v1/ai/socratic-tutor")
def ask_socratic_tutor(req: TutorPromptRequest) -> Dict[str, object]:
    enforce_proctoring_lockout(req.student_id, req.active_proctored_exam)
    try:
        client = get_gemini_client()
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Learner question: {req.question}",
            config={
                "system_instruction": (
                    "You are Dronacharya, a Socratic tutor on a tuition-free global LMS. "
                    "Guide step by step without giving final answers directly."
                ),
                "temperature": 0.4,
            },
        )
        reply_text = response.text or ""
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Vertex AI generation failed: {exc}",
        ) from exc
    return {
        "student_id": req.student_id,
        "proctored_lockout_enforced": True,
        "socratic_response": reply_text,
    }


@app.post("/api/v1/ai/courseware/draft")
def generate_courseware_draft(req: CoursewareGenerationRequest) -> Dict[str, object]:
    prompt = (
        f"Create a structured lesson outline, 3 practice questions, and phonetic "
        f"breakdown for track '{req.curriculum_track}' on topic '{req.topic}'. "
        f"Include Devanagari ({req.sanskrit_term_devanagari}), IAST "
        f"({req.sanskrit_term_iast}), and Swara notes. Mark as DRAFT pending tutor review."
    )
    try:
        client = get_gemini_client()
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config={"temperature": 0.3},
        )
        draft_markdown = response.text or ""
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Courseware generation failed: {exc}",
        ) from exc
    return {
        "status": "DRAFT_AWAITING_TUTOR_APPROVAL",
        "curriculum_track": req.curriculum_track,
        "topic": req.topic,
        "draft_content": draft_markdown,
    }
