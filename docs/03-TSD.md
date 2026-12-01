# Technical Specifications Document (TSD)
**Project Name:** Project Dronacharya  
**Document ID:** DRONA-TSD-001  
**Version:** 1.1 (Final Baseline)  
**Owner & Founder:** David A. Flynn  
**Parent Documents:** DRONA-BRD-001 (v1.1) & DRONA-SRS-001 (v1.1)  

---

## 1. System Architecture (100% Google Cloud Native)

```text
[Global Clients: Web (Next.js) | Android/iOS (Flutter) | Win/Mac Desktop Widgets]
                                       │
                        ┌──────────────▼──────────────┐
                        │ Google Cloud Anycast Global │
                        │  Load Balancer + Cloud CDN  │
                        │       + Cloud Armor WAF     │
                        └──────────────┬──────────────┘
                                       │
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
[Core LMS Microservice]      [Dronacharya AI Service]     [IKS & Proctor Service]
 (Cloud Run: Python/FastAPI)  (Cloud Run + Vertex AI)      (Cloud Run: MediaPipe/
  - Multi-Tenant & K12 Geo    - Gemini Flash RAG Tutor      Sanskrit/Jyotisha)
  - Scholarship & CGPA Cron   - Socratic & Exam Guardrail          │
  - B2B Billing & PPP Engine  - Chanting & Meter Coach             │
        │                              │                              │
        └──────────────────────────────┼──────────────────────────────┘
                                       │
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
[Cloud SQL: PostgreSQL 16]   [Firebase Auth & Firestore]   [Google Cloud Pub/Sub]
 (Multi-Region HA + pgvector) (Google Sign-In & Offline)    ├──► Gmail API
 - Users, Programs, Grades    - Real-Time Discussions       └──► WhatsApp Cloud API
 - Shloka & Vedic Corpus      - Exam Telemetry Events
 - Scholarship Ledger
```

---

## 2. Database Schema Specifications (Cloud SQL — PostgreSQL 16 + `pgvector`)

```sql
-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";

-- 1. Multi-Tenant Organizations (Public Free Global Campus vs. Paying B2B Institutions)
CREATE TABLE organizations (
    org_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    org_type VARCHAR(20) CHECK (org_type IN ('PUBLIC_FREE', 'PRIVATE_B2B')) NOT NULL,
    data_region VARCHAR(50) DEFAULT 'asia-south1', -- 'asia-south1', 'europe-west1', 'australia-southeast1', 'us-central1'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Country-Specific K-12 Curriculum Frameworks (Decoupled from Chronological Age)
CREATE TABLE country_k12_frameworks (
    framework_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    country_code CHAR(2) NOT NULL,               -- e.g., 'IN', 'US', 'GB', 'AU', 'NG', 'BR'
    board_code VARCHAR(50) NOT NULL,             -- e.g., 'NCERT_NEP2020', 'US_COMMON_CORE', 'UK_NATIONAL', 'AU_ACARA'
    universal_grade_level INT CHECK (universal_grade_level BETWEEN 1 AND 12) NOT NULL, -- Open to ANY age
    local_grade_label VARCHAR(50) NOT NULL,      -- e.g., 'Class 10' (IN), '10th Grade' (US), 'Year 11' (UK)
    school_stage_name VARCHAR(100),              -- e.g., 'Secondary Stage (NEP 2020)', 'Key Stage 4'
    academic_year_start_month INT NOT NULL,      -- e.g., 4 (April IN), 9 (Sept US/UK), 1 (Jan AU)
    grading_scale_type VARCHAR(30) CHECK (grading_scale_type IN ('PERCENTAGE', 'GPA_4_0', 'LETTER_A_F', 'UK_9_1', 'CGPA_10_0'))
);

-- 3. Users (Age-Agnostic Learners, Faculty, Parents, Admins)
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(org_id),
    firebase_uid VARCHAR(128) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(20) CHECK (role IN ('STUDENT', 'TEACHER', 'PARENT', 'TENANT_ADMIN', 'SUPER_ADMIN')) NOT NULL,
    birth_year INT NOT NULL,
    is_minor BOOLEAN GENERATED ALWAYS AS ((EXTRACT(YEAR FROM CURRENT_DATE) - birth_year) < 18) STORED,
    preferred_language VARCHAR(10) DEFAULT 'en',
    country_code CHAR(2) NOT NULL,
    cumulative_gpa NUMERIC(3, 2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Parent / Guardian Link for K-12 Minor Students
CREATE TABLE parent_student_links (
    parent_id UUID REFERENCES users(user_id),
    student_id UUID REFERENCES users(user_id),
    whatsapp_number VARCHAR(30),
    whatsapp_alerts_enabled BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (parent_id, student_id)
);

-- 5. Academic Programs (K-12, Technical & Non-Technical UG/PG Degrees, Classical IKS)
CREATE TABLE academic_programs (
    program_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(org_id),
    country_code CHAR(2),
    framework_id UUID REFERENCES country_k12_frameworks(framework_id),
    education_level VARCHAR(30) CHECK (education_level IN (
        'K12_PRIMARY', 'K12_MIDDLE', 'K12_SECONDARY', 'K12_SENIOR_SEC',
        'UG_TECHNICAL', 'UG_NON_TECHNICAL', 'PG_GRADUATE', 'IKS_CLASSICAL'
    )) NOT NULL,
    title VARCHAR(255) NOT NULL,
    total_credits_required INT DEFAULT 0,
    is_tuition_free BOOLEAN DEFAULT TRUE CHECK (is_tuition_free = TRUE)
);

-- 6. Tuition-Free Courses
CREATE TABLE courses (
    course_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    program_id UUID REFERENCES academic_programs(program_id),
    org_id UUID REFERENCES organizations(org_id),
    code VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    is_tuition_free BOOLEAN DEFAULT TRUE CHECK (is_tuition_free = TRUE),
    assessment_fee_usd NUMERIC(6, 2) DEFAULT 20.00,
    syllabus_rag_index_id VARCHAR(255)
);

-- 7. UoPeople-Style Automated Scholarship & CGPA Fee Waiver Engine
CREATE TABLE scholarships (
    scholarship_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(user_id) UNIQUE,
    sponsor_name VARCHAR(255) DEFAULT 'Platform General Scholarship Fund',
    waiver_percentage INT CHECK (waiver_percentage BETWEEN 1 AND 100) DEFAULT 100,
    min_required_gpa NUMERIC(3, 2) DEFAULT 2.00,
    status VARCHAR(20) CHECK (status IN ('PENDING', 'ACTIVE', 'PROBATION', 'REVOKED')) DEFAULT 'PENDING',
    last_evaluated_term VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 8. Scholarship Pool Cross-Subsidy Ledger (25% of Net B2B & Certificate Revenue)
CREATE TABLE scholarship_pool_ledger (
    ledger_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transaction_type VARCHAR(30) CHECK (transaction_type IN ('B2B_CONTRIBUTION', 'CERT_CONTRIBUTION', 'SCHOLARSHIP_DISBURSEMENT')),
    reference_txn_id VARCHAR(128) NOT NULL,
    amount_usd NUMERIC(12, 2) NOT NULL,
    balance_after_usd NUMERIC(14, 2) NOT NULL,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 9. Term Enrollments & Gradebook Records
CREATE TABLE term_enrollments (
    enrollment_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(user_id),
    course_id UUID REFERENCES courses(course_id),
    term_code VARCHAR(20) NOT NULL,
    final_percentage NUMERIC(5, 2),
    grade_points NUMERIC(3, 2),
    credits INT DEFAULT 3,
    status VARCHAR(20) CHECK (status IN ('ENROLLED', 'COMPLETED', 'FAILED', 'WITHDRAWN')) DEFAULT 'ENROLLED'
);

-- 10. Classical Sanskrit, 4 Vedas, Upanishads, Puranas, Epics & IKS Corpus
CREATE TABLE iks_scripture_verses (
    verse_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    course_id UUID REFERENCES courses(course_id),
    tradition VARCHAR(50) CHECK (tradition IN (
        'RIG_VEDA', 'YAJUR_VEDA', 'SAMA_VEDA', 'ATHARVA_VEDA',
        'UPANISHAD', 'PURANA', 'RAMAYANA', 'MAHABHARATA', 'VEDIC_MATH', 'JYOTISHA'
    )) NOT NULL,
    reference_code VARCHAR(100) NOT NULL,
    devanagari_text TEXT NOT NULL,
    iast_transliteration TEXT NOT NULL,
    padapatha_sandhi_split JSONB,
    chandas_meter VARCHAR(50),
    translations JSONB NOT NULL,
    reference_audio_gcs_uri VARCHAR(512),
    embedding VECTOR(768)
);

-- 11. Lightweight Browser AI Proctored Exam Sessions
CREATE TABLE proctored_exam_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(user_id),
    course_id UUID REFERENCES courses(course_id),
    honor_code_accepted_at TIMESTAMP WITH TIME ZONE NOT NULL,
    fee_waived_by_scholarship BOOLEAN DEFAULT FALSE,
    integrity_score NUMERIC(5, 2) DEFAULT 100.00,
    flag_events JSONB DEFAULT '[]'::jsonb,
    status VARCHAR(20) CHECK (status IN ('IN_PROGRESS', 'SUBMITTED', 'FLAGGED_REVIEW', 'VERIFIED')) DEFAULT 'IN_PROGRESS',
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 12. Employability & Competency Verification Badges (QR-Verifiable)
CREATE TABLE learner_competency_badges (
    badge_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id UUID REFERENCES users(user_id),
    skill_domain VARCHAR(100) NOT NULL,
    proficiency_tier VARCHAR(30) CHECK (proficiency_tier IN ('FOUNDATIONAL', 'PRACTITIONER', 'MASTERY')),
    verification_hash VARCHAR(128) UNIQUE NOT NULL,
    issued_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 3. REST API Specifications (FastAPI on Cloud Run)

### 3.1 Age-Agnostic Country K–12 Enrollment
* **Endpoint:** `POST /api/v1/k12/enroll`
* **Behavior:** Resolves local grade label and board curriculum using `(country_code, universal_grade_level)` without any chronological age check.
* **Request:**
```json
{
  "universal_grade_level": 10,
  "country_code": "IN",
  "board_code": "NCERT_NEP2020"
}
```
* **Response (`201 Created`):**
```json
{
  "enrollment_status": "ACTIVE",
  "local_grade_label": "Class 10",
  "school_stage": "Secondary Stage (NEP 2020)",
  "tuition_fee_usd": 0.00
}
```
