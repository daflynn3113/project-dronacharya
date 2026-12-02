from datetime import datetime, timezone
from enum import Enum
from typing import Callable, Dict, List
from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field


class Role(str, Enum):
    STUDENT = "student"
    TUTOR = "tutor"
    GUARDIAN = "guardian"
    ADMIN = "admin"


class WorkflowStage(str, Enum):
    SUBMITTED = "submitted"
    IN_GRADING_QUEUE = "in_grading_queue"
    GRADE_PUBLISHED = "grade_published"
    GUARDIAN_NOTIFIED = "guardian_notified"


class UserContext(BaseModel):
    user_id: str
    role: Role
    region: str = "IN"
    cgpa: float = Field(default=3.20, ge=0.0, le=4.0)


class GuardianLinkRequest(BaseModel):
    guardian_id: str
    student_id: str
    relationship: str = "parent"
    verification_code: str


class SubmissionEvent(BaseModel):
    submission_id: str
    student_id: str
    course_code: str
    score_percent: float = Field(..., ge=0.0, le=100.0)
    weight_credits: float = Field(default=3.0, gt=0.0)


class WorkflowRecord(BaseModel):
    submission_id: str
    student_id: str
    course_code: str
    stage: WorkflowStage
    updated_cgpa: float
    scholarship_eligible: bool
    guardian_alerts: List[str]
    updated_at: str


app = FastAPI(title="Dronacharya RBAC & Workflow Engine")
GUARDIAN_LINKS: Dict[str, List[str]] = {}
WORKFLOW_STORE: Dict[str, WorkflowRecord] = {}
VALID_LINK_CODES: Dict[str, str] = {"DRONA-LINK-2026": "stu_001"}


def get_current_user(
    x_user_id: str = Header(default="stu_001"),
    x_user_role: Role = Header(default=Role.STUDENT),
    x_user_region: str = Header(default="IN"),
    x_user_cgpa: float = Header(default=3.20),
) -> UserContext:
    return UserContext(
        user_id=x_user_id,
        role=x_user_role,
        region=x_user_region,
        cgpa=x_user_cgpa,
    )


def require_roles(*allowed_roles: Role) -> Callable:
    def _checker(user: UserContext = Depends(get_current_user)) -> UserContext:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' is not authorized.",
            )
        return user

    return _checker


def recalculate_cgpa(current_cgpa: float, score_percent: float) -> float:
    grade_points_4 = round((score_percent / 100.0) * 4.0, 2)
    return max(0.0, min(4.0, round(((current_cgpa * 3.0) + grade_points_4) / 4.0, 2)))


@app.post("/api/v1/guardians/link", status_code=status.HTTP_201_CREATED)
def link_guardian_to_student(
    payload: GuardianLinkRequest,
    user: UserContext = Depends(require_roles(Role.GUARDIAN, Role.ADMIN)),
):
    if VALID_LINK_CODES.get(payload.verification_code) != payload.student_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid guardian verification code.",
        )
    linked = GUARDIAN_LINKS.setdefault(payload.guardian_id, [])
    if payload.student_id not in linked:
        linked.append(payload.student_id)
    return {
        "status": "linked",
        "linked_by": user.user_id,
        "guardian_id": payload.guardian_id,
        "student_id": payload.student_id,
        "relationship": payload.relationship,
    }


@app.post("/api/v1/workflows/grade-and-notify", response_model=WorkflowRecord)
def run_grading_workflow(
    event: SubmissionEvent,
    user: UserContext = Depends(require_roles(Role.TUTOR, Role.ADMIN)),
):
    new_cgpa = recalculate_cgpa(user.cgpa, event.score_percent)
    scholarship_ok = new_cgpa >= 2.00
    guardians = [
        gid for gid, s_list in GUARDIAN_LINKS.items() if event.student_id in s_list
    ]
    alerts = [
        (
            f"Guardian {gid}: {event.student_id} scored {event.score_percent}% in "
            f"{event.course_code}. CGPA={new_cgpa:.2f}/4.00; "
            f"Waiver={'ACTIVE' if scholarship_ok else 'AT RISK'}."
        )
        for gid in guardians
    ]
    rec = WorkflowRecord(
        submission_id=event.submission_id,
        student_id=event.student_id,
        course_code=event.course_code,
        stage=(
            WorkflowStage.GUARDIAN_NOTIFIED
            if alerts
            else WorkflowStage.GRADE_PUBLISHED
        ),
        updated_cgpa=new_cgpa,
        scholarship_eligible=scholarship_ok,
        guardian_alerts=alerts,
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    WORKFLOW_STORE[event.submission_id] = rec
    return rec


@app.get("/api/v1/guardians/{guardian_id}/student/{student_id}/progress")
def view_student_progress(
    guardian_id: str,
    student_id: str,
    user: UserContext = Depends(require_roles(Role.GUARDIAN, Role.TUTOR, Role.ADMIN)),
):
    if user.role == Role.GUARDIAN and student_id not in GUARDIAN_LINKS.get(
        guardian_id, []
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Guardian is not linked to this student.",
        )
    records = [r for r in WORKFLOW_STORE.values() if r.student_id == student_id]
    return {
        "guardian_id": guardian_id,
        "student_id": student_id,
        "records_count": len(records),
        "records": records,
    }
