# Requirements Traceability Matrix (RTM) & Automated QA Suite
**Project Name:** Project Dronacharya  
**Document ID:** DRONA-RTM-001  
**Version:** 1.1 (Final Baseline)  
**Owner & Founder:** David A. Flynn  
**Parent Documents:** DRONA-BRD-001, DRONA-SRS-001, DRONA-TSD-001  

---

## 1. End-to-End Requirements Traceability Matrix (RTM)
Every Business Requirement (`BR-*`) maps forward to Software Requirements (`SRS-*`), Technical Components (`DRONA-TSD-001`), and Automated Regression Test Cases (`TC-REG-*`).

| **BRD ID** | **SRS ID** | **TSD Component / Endpoint** | **Automated Test ID** | **Test Type & Priority** |
|---|---|---|---|---|
| `BR-LMS-01` | `SRS-FR-004` | `courses.is_tuition_free = TRUE` & Enrollment API | `TC-REG-001` | Integration / P0 (Blocker) |
| `BR-FIN-01` | `SRS-FR-002` | `users.is_minor` flag & Zero-Ad Guardrail | `TC-REG-002` | Security & E2E / P0 |
| `BR-K12-01` | `SRS-FR-023` | `country_k12_frameworks` & Geo-Curriculum API | `TC-REG-003` | Unit & API / P0 |
| `BR-SCH-02` | `SRS-FR-012` | `POST /api/v1/internal/cron/evaluate-scholarships` | `TC-REG-004` | Unit & Cron / P0 (Blocker) |
| `BR-FIN-05` | `SRS-FR-013` | `scholarship_pool_ledger` 25% Cross-Subsidy Trigger | `TC-REG-005` | Financial Unit / P0 |
| `BR-EXM-02` | `SRS-FR-008` | Honor Code Digital Gate (`honor_code_accepted_at`) | `TC-REG-006` | API & E2E / P0 |
| `BR-EXM-03` | `SRS-FR-009` | `POST /api/v1/exams/{session_id}/telemetry` | `TC-REG-007` | API & Vision Mock / P0 |
| `BR-AI-01` | `SRS-FR-015` | `POST /api/v1/ai/tutor/ask` Exam Lockout Guardrail | `TC-REG-008` | Security & API / P0 (Blocker) |
| `BR-IKS-01` | `SRS-FR-019..22` | `iks_scripture_verses` & `POST /api/v1/iks/sanskrit/evaluate-chant` | `TC-REG-009` | Functional & Unicode / P1 |
| `BR-LOC-01` | `SRS-FR-003` | Multi-language & RTL (`dir="rtl"`) UI Rendering | `TC-REG-010` | Playwright E2E / P1 |
| `BR-INT-02` | `SRS-FR-016` | Cloud Pub/Sub -> WhatsApp & Gmail Parent Alerts | `TC-REG-011` | Integration Mock / P1 |
| `BR-APP-03` | `SRS-FR-018` | `GET /api/v1/widgets/summary` (Win/Mac Widgets) | `TC-REG-012` | Contract & Cache / P2 |
| `BR-NFR-03` | `SRS-NFR-004` | Regional Data Residency Router (`asia-south1`, `australia-southeast1`) | `TC-REG-013` | Infra & Compliance / P0 |
| `BR-NFR-04` | `SRS-NFR-005` | CI/CD License Scanner (Zero AGPL/GPL check) | `TC-REG-014` | DevSecOps Gate / P0 |
| `BR-AGE-01` | `SRS-FR-024` | Age-Agnostic K–12 & Higher Ed Open Enrollment | `TC-REG-015` | Unit & API / P0 (Blocker) |
| `BR-EMP-01` | `SRS-FR-025` | `learner_competency_badges` QR Verification API | `TC-REG-016` | Integration / P1 |

---

## 2. Detailed P0 Automated Test Case Specifications

### `TC-REG-001`: Tuition-Free Enforcement Guarantee
* **Objective:** Guarantee that no `PUBLIC_FREE` K–12, UG, PG, or IKS course can ever require tuition payment.
* **Steps:**
  1. Attempt DB insert/update setting `is_tuition_free = FALSE` on a `PUBLIC_FREE` course.
  2. Call `POST /api/v1/courses/{course_id}/enroll` as a student with `$0` balance.
* **Expected Result:** PostgreSQL rejects `is_tuition_free = FALSE` via `CHECK` constraint; API returns `201 Created` and unlocks all OER modules and self-quizzes.

### `TC-REG-002`: Minor Protection & Zero Third-Party Ad Enforcement
* **Objective:** Verify that learners under 18 (`is_minor = TRUE`) have ad-tracking disabled and zero third-party ad network scripts served across all routes.
* **Steps:**
  1. Register a student with `birth_year = 2012` (`is_minor = TRUE`).
  2. Inspect rendered dashboard HTML/DOM and API headers.
* **Expected Result:** `is_minor` evaluates to `TRUE`; zero ad-network domains (e.g., `googlesyndication.com`, `doubleclick.net`) appear in DOM or CSP headers.

### `TC-REG-003`: Country-Specific K–12 Framework Mapping
* **Objective:** Verify K–12 learners receive localized grade nomenclature, school calendars, and national board curricula.
* **Steps:**
  1. Enroll Learner A (`country_code='IN'`, `universal_grade_level=10`).
  2. Enroll Learner B (`country_code='GB'`, `universal_grade_level=10`).
  3. Enroll Learner C (`country_code='AU'`, `universal_grade_level=10`).
* **Expected Result:** Learner A receives **Class 10 (NCERT/NEP 2020, April start)**; Learner B receives **Year 11 (UK Key Stage 4 / GCSE, September start)**; Learner C receives **Year 10 (ACARA, January start)**.

### `TC-REG-004`: UoPeople-Style Scholarship & CGPA ≥ 2.00 Renewal Cron
* **Objective:** Verify automated 100% assessment fee waiver renewal for students maintaining `CGPA >= 2.00` and probation/revocation state transitions below `2.00`.
* **Steps:**
  1. Student 1 (`ACTIVE` scholarship) finishes term with `CGPA = 3.84`.
  2. Student 2 (`ACTIVE` scholarship) finishes term with `CGPA = 1.85`.
  3. Student 3 (`PROBATION` scholarship) finishes term with `CGPA = 1.90`.
  4. Execute `POST /api/v1/internal/cron/evaluate-scholarships`.
* **Expected Result:**
  * Student 1 remains `ACTIVE` (100% assessment waiver).
  * Student 2 transitions to `PROBATION` (waiver retained for 1 grace term + alert queued).
  * Student 3 transitions to `REVOKED` (checkout fee reverts to PPP-adjusted rate).

### `TC-REG-005`: Automated 25% Scholarship Pool Cross-Subsidy Ledger
* **Objective:** Verify that settled B2B institutional invoices and paid certificate fees automatically credit 25% of net proceeds into `scholarship_pool_ledger`.
* **Steps:**
  1. Simulate a settled B2B SaaS payment of `$1,000.00 USD`.
  2. Query `scholarship_pool_ledger`.
* **Expected Result:** A `B2B_CONTRIBUTION` entry of `$250.00 USD` is recorded and `balance_after_usd` increments by `$250.00`.

### `TC-REG-006`: Academic Honor Code Gate Enforcement
* **Objective:** Verify that no `GRADED_QUIZ` or `PROCTORED_EXAM` session can start without a recorded `honor_code_accepted_at` timestamp.
* **Steps:**
  1. Call `POST /api/v1/exams/start` with `honor_code_accepted = false`.
  2. Retry with `honor_code_accepted = true`.
* **Expected Result:** Step 1 fails with `HTTP 400 Bad Request (HONOR_CODE_REQUIRED)`; Step 2 succeeds with `HTTP 201 Created` and records UTC timestamp.

### `TC-REG-007`: Browser AI Proctoring Integrity Deduction & Auto-Flagging
* **Objective:** Verify client-side MediaPipe/browser anomaly events deduct integrity points and flag sessions below `70.0`.
* **Steps:**
  1. Start exam session (`integrity_score = 100.0`).
  2. Submit telemetry events `MULTIPLE_FACES` (-25) and `TAB_SWITCH` (-15).
* **Expected Result:** `integrity_score` updates to `60.0` and session status transitions to `FLAGGED_REVIEW`.

### `TC-REG-008`: Dronacharya AI Tutor Exam Lockout Guardrail
* **Objective:** Verify the Socratic AI Tutor cannot be queried during an active `PROCTORED_EXAM` or `GRADED_QUIZ`.
* **Steps:**
  1. Start `PROCTORED_EXAM` session (`status = 'IN_PROGRESS'`).
  2. Send `POST /api/v1/ai/tutor/ask` with valid student JWT.
* **Expected Result:** API blocks request with `HTTP 403 Forbidden` and error code `AI_LOCKED_DURING_EXAM`.

### `TC-REG-009`: Sanskrit Devanagari Swara, IAST & Chanting Evaluation
* **Objective:** Verify Vedic pitch accent rendering and Sanskrit audio recitation scoring.
* **Steps:**
  1. Query `GET /api/v1/iks/verses/RV.1.1.1`.
  2. Submit `.opus` recitation clip to `POST /api/v1/iks/sanskrit/evaluate-chant`.
* **Expected Result:** UTF-8 response preserves Vedic Swara diacritics (`अग्निमीळे`), valid IAST (`agnimīḷe`), word-by-word Sandhi breakdown, and syllable accuracy + *Chandas* meter verification.

### `TC-REG-015`: Age-Agnostic Open Schooling Guarantee
* **Objective:** Ensure no chronological age bar blocks enrollment in K–12 or Higher Ed courses.
* **Steps:**
  1. Submit `POST /api/v1/k12/enroll` for learners born in `2016` (child), `1990` (adult), and `1955` (senior citizen).
* **Expected Result:** All three requests succeed with `HTTP 201 Created` and `enrollment_status = "ACTIVE"`.

---

## 3. Automated Regression Testing Suite (`pytest` Reference Implementation)
Target File: `backend/tests/regression/test_dronacharya_core.py`

```python
import pytest
from httpx import AsyncClient
from app.main import app
from app.services.scholarship import evaluate_scholarship_eligibility
from app.services.k12_localization import resolve_k12_grade_profile

# TC-REG-003: Country-Specific K-12 Nomenclature & Board Resolution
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

# TC-REG-004: Automated CGPA >= 2.00 Scholarship Renewal Logic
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

# TC-REG-008: AI Tutor Lockout During Active Proctored Exam
@pytest.mark.asyncio
async def test_ai_tutor_blocked_during_active_exam(mock_student_with_active_exam_jwt):
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/ai/tutor/ask",
            headers={"Authorization": f"Bearer {mock_student_with_active_exam_jwt}"},
