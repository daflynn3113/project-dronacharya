from pathlib import Path


ROOT = Path(__file__).resolve().parent


def write_utf8(rel_path: str, content: str) -> Path:
    target = ROOT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.lstrip("\n"), encoding="utf-8")
    return target


def main() -> None:
    for pkg in ("backend", "backend/integrations", "backend/ai"):
        init_file = ROOT / pkg / "__init__.py"
        init_file.parent.mkdir(parents=True, exist_ok=True)
        if not init_file.exists():
            init_file.write_text("", encoding="utf-8")

    rbac_code = """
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
"""

    hub_code = """
import base64
from email.message import EmailMessage
import os
from typing import Any, Dict, List, Optional
import httpx


class EcosystemHub:
    def __init__(
        self,
        whatsapp_phone_number_id: Optional[str] = None,
        whatsapp_token: Optional[str] = None,
        youtube_api_key: Optional[str] = None,
        gmail_sender: str = "noreply@dronacharya.edu.in",
    ) -> None:
        self.whatsapp_phone_number_id = whatsapp_phone_number_id or os.getenv(
            "WHATSAPP_PHONE_NUMBER_ID", ""
        )
        self.whatsapp_token = whatsapp_token or os.getenv(
            "WHATSAPP_ACCESS_TOKEN", ""
        )
        self.youtube_api_key = youtube_api_key or os.getenv("YOUTUBE_API_KEY", "")
        self.gmail_sender = gmail_sender

    async def send_whatsapp_template(
        self,
        recipient_e164: str,
        template_name: str,
        language_code: str,
        body_params: List[str],
    ) -> Dict[str, Any]:
        if not self.whatsapp_phone_number_id or not self.whatsapp_token:
            return {
                "channel": "whatsapp",
                "mode": "dry_run",
                "to": recipient_e164,
                "template": template_name,
                "params": body_params,
            }
        url = (
            f"https://graph.facebook.com/v21.0/"
            f"{self.whatsapp_phone_number_id}/messages"
        )
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient_e164,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language_code},
                "components": [
                    {
                        "type": "body",
                        "parameters": [{"type": "text", "text": p} for p in body_params],
                    }
                ],
            },
        }
        headers = {
            "Authorization": f"Bearer {self.whatsapp_token}",
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            return resp.json()

    def build_gmail_raw_message(
        self, to_email: str, subject: str, html_body: str
    ) -> str:
        msg = EmailMessage()
        msg["From"] = self.gmail_sender
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(
            "View this Dronacharya academic update in an HTML-capable client."
        )
        msg.add_alternative(html_body, subtype="html")
        return base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")

    async def send_gmail_message(
        self, gmail_service: Any, to_email: str, subject: str, html_body: str
    ) -> Dict[str, Any]:
        raw_payload = {
            "raw": self.build_gmail_raw_message(to_email, subject, html_body)
        }
        sent = (
            gmail_service.users()
            .messages()
            .send(userId="me", body=raw_payload)
            .execute()
        )
        return {"channel": "gmail", "message_id": sent.get("id"), "to": to_email}

    async def fetch_curated_playlist_items(
        self, playlist_id: str, max_results: int = 10
    ) -> List[Dict[str, str]]:
        if not self.youtube_api_key:
            return [
                {
                    "video_id": "SAMPLE_VEDA_01",
                    "title": "Rig Veda & Devanagari Swara Phonetics - Module 1",
                    "offline_cache_eligible": "true",
                }
            ]
        url = "https://www.googleapis.com/youtube/v3/playlistItems"
        params = {
            "part": "snippet,contentDetails",
            "playlistId": playlist_id,
            "maxResults": max_results,
            "key": self.youtube_api_key,
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        return [
            {
                "video_id": item.get("snippet", {})
                .get("resourceId", {})
                .get("videoId", ""),
                "title": item.get("snippet", {}).get("title", "Untitled Lecture"),
                "published_at": item.get("snippet", {}).get("publishedAt", ""),
                "offline_cache_eligible": "true",
            }
            for item in data.get("items", [])
        ]
"""

    ai_code = """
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
"""

    tf_code = """
terraform {
  required_version = ">= 1.7.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

variable "project_id" {
  type = string
}

variable "primary_region" {
  type    = string
  default = "asia-south1"
}

variable "container_image" {
  type = string
}

variable "regions" {
  type    = list(string)
  default = ["asia-south1", "us-central1", "europe-west1", "australia-southeast1"]
}

provider "google" {
  project = var.project_id
  region  = var.primary_region
}

resource "google_cloud_run_v2_service" "dronacharya_api" {
  for_each = toset(var.regions)
  name     = "dronacharya-api-${each.key}"
  location = each.key
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    scaling {
      min_instance_count = each.key == var.primary_region ? 1 : 0
      max_instance_count = 50
    }
    containers {
      image = var.container_image
      ports {
        container_port = 8080
      }
    }
  }
}

resource "google_compute_region_network_endpoint_group" "run_neg" {
  for_each              = toset(var.regions)
  name                  = "dronacharya-neg-${each.key}"
  network_endpoint_type = "SERVERLESS"
  region                = each.key

  cloud_run {
    service = google_cloud_run_v2_service.dronacharya_api[each.key].name
  }
}

resource "google_compute_security_policy" "dronacharya_armor" {
  name = "dronacharya-global-waf"

  rule {
    action   = "allow"
    priority = 2147483647
    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }
  }
}

resource "google_compute_backend_service" "dronacharya_backend" {
  name                  = "dronacharya-global-backend"
  protocol              = "HTTP"
  port_name             = "http"
  timeout_sec           = 30
  enable_cdn            = true
  security_policy       = google_compute_security_policy.dronacharya_armor.id
  load_balancing_scheme = "EXTERNAL_MANAGED"

  dynamic "backend" {
    for_each = google_compute_region_network_endpoint_group.run_neg
    content {
      group = backend.value.id
    }
  }
}

resource "google_compute_url_map" "dronacharya_url_map" {
  name            = "dronacharya-global-url-map"
  default_service = google_compute_backend_service.dronacharya_backend.id
}

resource "google_compute_target_http_proxy" "dronacharya_http_proxy" {
  name    = "dronacharya-http-proxy"
  url_map = google_compute_url_map.dronacharya_url_map.id
}

resource "google_compute_global_forwarding_rule" "dronacharya_global_fr" {
  name                  = "dronacharya-global-lb-rule"
  target                = google_compute_target_http_proxy.dronacharya_http_proxy.id
  port_range            = "80"
  load_balancing_scheme = "EXTERNAL_MANAGED"
}
"""

    written = [
        write_utf8("backend/rbac_workflows.py", rbac_code),
        write_utf8("backend/integrations/ecosystem_hub.py", hub_code),
        write_utf8("backend/ai/socratic_and_courseware.py", ai_code),
        write_utf8("infra/multi_region_lb.tf", tf_code),
    ]
    for path in written:
        print(f"Wrote: {path}")


if __name__ == "__main__":
    main()