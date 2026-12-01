# Software Requirements Specification (SRS)
**Project Name:** Project Dronacharya  
**Document ID:** DRONA-SRS-001  
**Version:** 1.1 (Final Baseline)  
**Owner & Founder:** David A. Flynn  
**Parent Document:** DRONA-BRD-001 (v1.1)   

---

## 1. System Overview & Actors
**Project Dronacharya** is a cloud-native, multi-tenant, 100% proprietary Learning Management System (LMS) and AI Tutoring/Proctoring platform hosted on **Google Cloud Platform (GCP)**.

### 1.1 System Actors
1. **Student / Lifelong Learner (`ROLE_STUDENT`):** Any individual of any age accessing tuition-free K–12, UG, PG, or IKS courses, AI tutoring, peer discussions, scholarships, and proctored exams.
2. **Teacher / Faculty (`ROLE_TEACHER`):** Instructor creating/curating OER modules, configuring rubrics, reviewing AI-flagged exams, and mentoring learners.
3. **Parent / Guardian (`ROLE_PARENT`):** Linked observer for K–12 minor students (`is_minor = TRUE`) receiving academic progress and automated WhatsApp/Gmail alerts.
4. **Tenant Admin (`ROLE_TENANT_ADMIN`):** Administrator managing private paying B2B institutions (`PRIVATE_B2B`).
5. **Global Super Admin (`ROLE_SUPER_ADMIN`):** India HQ operator overseeing global infrastructure, scholarship pool allocations, and regional data residency.

---

## 2. Functional Requirements (Mapped to BRD)

### 2.1 Identity, Multi-Tenancy & Age-Agnostic Access
* **SRS-FR-001 (Google Sign-In & Role Provisioning — Maps to `BR-INT-01`, `BR-ROLE-01..05`):**
  * The system shall authenticate users via **Firebase Auth / Google Identity Platform** (OAuth 2.0 / OIDC) supporting Google Sign-In and email/password fallback.
  * Upon registration, the system shall capture `country_code` (via IP geolocation with manual override), `birth_year`, and `preferred_language`, assigning the user to either the `PUBLIC_FREE` global campus or a specific `PRIVATE_B2B` tenant.
* **SRS-FR-002 (Minor Safety & Parent Linking — Maps to `BR-ROLE-03`, `BR-FIN-01`):**
  * Users with `(current_year - birth_year) < 18` shall be flagged `is_minor = TRUE`, enforcing child-safe AI guardrails, zero ad-tracking cookies, and cryptographic invite-code linking with `ROLE_PARENT` accounts.
* **SRS-FR-003 (Multi-Language & RTL Rendering — Maps to `BR-LOC-01`):**
  * The UI shall dynamically render in 30+ global languages (including Hindi, Sanskrit, English, Spanish, Arabic, French, Portuguese, Swahili, Mandarin) and automatically switch to Right-to-Left (`dir="rtl"`) layout for Arabic and Hebrew.
* **SRS-FR-024 (Age-Agnostic Open Enrollment — Maps to `BR-AGE-01`):**
  * No K–12, Undergraduate, Graduate, or IKS course endpoint shall enforce a minimum or maximum chronological age limit. Any learner of any age may enroll in foundational K–12 levels (`universal_grade_level` 1–12) or higher-education programs.
  * The system shall offer an optional **AI Adaptive Placement Diagnostic** allowing older or returning learners to test out of mastered modules and start at their exact competency level.

### 2.2 Country-Specific K–12, Higher Ed & Tuition-Free OER Engine
* **SRS-FR-004 (Tuition-Free Enforcement — Maps to `BR-LMS-01`, `BR-FIN-03`):**
  * The database schema and API layer shall enforce `is_tuition_free = TRUE` on all `PUBLIC_FREE` courses. No API endpoint may require payment to enroll, view lessons, participate in forums, or take ungraded self-quizzes.
* **SRS-FR-023 (Country-Tailored K–12 Curriculum Mapping — Maps to `BR-K12-01`):**
  * The system shall map normalized K–12 levels (`1–12`) to country-specific school frameworks (`NCERT_NEP2020` for India, `US_COMMON_CORE` for USA, `UK_NATIONAL` for UK, `AU_ACARA` for Australia, etc.), rendering local grade labels (e.g., *Class 10* vs. *Year 11*), local academic calendars, and local grading scales.
* **SRS-FR-025 (Technical & Non-Technical Degree Engine — Maps to `BR-HED-01`, `BR-EMP-01`):**
  * The system shall support credit-hour degree programs across Technical (`B.Sc. CS`, `B.Tech`, `BCA`, `M.Sc.`) and Non-Technical (`B.A.`, `B.Com`, `BBA`, `MBA`, `M.A.`) tracks, issuing QR-verifiable digital competency badges and transcripts upon milestone completion.
* **SRS-FR-005 (Zero-Bandwidth OER Content Delivery — Maps to `BR-LMS-01`, `BR-INT-01`):**
  * Courses shall be structured into `Modules -> Lessons -> Learning Items`, supporting embedded **YouTube Data API** videos, **Google Drive** viewers, OpenStax/MIT OCW/NPTEL links, and compressed Markdown text (< 50 KB per lesson) for offline caching.
* **SRS-FR-006 (Threaded Discussion Forums — Maps to `BR-LMS-01`):**
  * Each module shall support threaded discussions with optional *"Post-First"* mode and automated AI toxicity/spam moderation.

### 2.3 Indian Knowledge Systems (IKS), Sanskrit & Ancient Indian Sciences
* **SRS-FR-019 (Devanagari Swara & IAST Script Engine — Maps to `BR-IKS-01`):**
  * The text rendering engine shall natively display Unicode **Devanagari** with Vedic pitch accent markers (*Swara*: Udatta, Anudatta, Svarita) alongside toggleable **IAST** transliteration and multi-language translations.
* **SRS-FR-020 (Shloka & Verse Study Architecture — Maps to `BR-IKS-01`):**
  * The scripture repository shall index verses across the **4 Vedas (Rig, Yajur, Sama, Atharva)**, **Upanishads**, **Puranas**, **The Ramayana**, and **The Mahabharata** with word-by-word *Padapatha* (Sandhi split), *Anvaya* (prose order), *Chandas* (meter), and traditional commentaries.
* **SRS-FR-021 (AI Sanskrit Chanting & Pronunciation Coach — Maps to `BR-IKS-01`):**
  * Using **Google Cloud Speech-to-Text + Gemini Audio**, the system shall evaluate uploaded `.opus` student recitations against master recordings for syllable accuracy, vowel length (*Hrasva/Dirgha*), and meter.
* **SRS-FR-022 (Ancient Indian Sciences Sandboxes — Maps to `BR-IKS-01`):**
  * **Vedic Mathematics:** Interactive step-by-step *Sutra* solver and timed mental-calculation drills.
  * **Jyotisha (Astronomy & Astrology):** Computational ephemeris engine generating *Panchanga*, *Tithi*, *Nakshatra*, planetary longitudes, and celestial chart visualizations.

### 2.4 Assessments, Peer Grading & Lightweight AI Proctoring
* **SRS-FR-007 (Quiz & Exam Engine — Maps to `BR-EXM-01`):**
  * Support `SELF_QUIZ` (ungraded, instant feedback), `GRADED_QUIZ` (timed, randomized question banks), and `PROCTORED_EXAM` (final credential assessment) across MCQ, Multi-Select, Formula, Code Sandbox, and Essay formats.
* **SRS-FR-008 (Mandatory Honor Code Gate — Maps to `BR-EXM-02`):**
  * Before starting any `GRADED_QUIZ` or `PROCTORED_EXAM`, the client must capture a timestamped digital acceptance (`honor_code_accepted_at`) of the Academic Code of Conduct.
* **SRS-FR-009 (Client-Side Browser AI Proctoring — Maps to `BR-EXM-03`):**
  * During `PROCTORED_EXAM` sessions, a local **MediaPipe / TensorFlow.js** WebWorker shall detect missing faces, multiple faces, sustained off-screen gaze (>5s), and browser tab/fullscreen exits (`visibilitychange`).
  * Only lightweight JSON anomaly events and compressed keyframes shall be sent to Cloud Run, deducting from `integrity_score = 100.0`. Sessions ending `< 70.0` automatically transition to `FLAGGED_REVIEW`.
* **SRS-FR-010 (Peer Assessment with AI Rubric Moderation — Maps to `BR-EXM-01`):**
  * Double-blind peer grading (3 peers per essay) moderated by **Vertex AI (Gemini Flash)** to flag >25% scoring variance for instructor review.

### 2.5 UoPeople-Style Scholarship & CGPA Engine
* **SRS-FR-011 (PPP Pricing & Scholarship Application — Maps to `BR-FIN-03`, `BR-SCH-01`):**
  * Non-scholarship learners pay `base_fee_usd * country_ppp_multiplier` at proctored exam checkout. Approved scholarship recipients (`status = 'ACTIVE'`, `waiver_percentage = 100`) pay **$0.00**.
* **SRS-FR-012 (Automated Term-End CGPA Renewal Cron — Maps to `BR-SCH-02`):**
  * At the end of each term, a **Cloud Scheduler + Cloud Run** job calculates `CGPA` (0.00–4.00 scale):
    * `CGPA >= 2.00` -> Renew `ACTIVE` status (100% fee waiver).
    * `CGPA < 2.00` (first occurrence) -> Transition to `PROBATION` (waiver retained for 1 grace term + alert).
    * `CGPA < 2.00` (consecutive term) -> Transition to `REVOKED` with appeal workflow.
* **SRS-FR-013 (Automated Scholarship Pool Ledger — Maps to `BR-FIN-04`, `BR-FIN-05`):**
  * Settled B2B SaaS invoices and paid credential transactions automatically credit `25%` of net revenue to `scholarship_pool_ledger`.

### 2.6 Dronacharya AI Tutor, Integrations & Multi-Platform Clients
* **SRS-FR-014 (Syllabus-Grounded RAG Tutor — Maps to `BR-AI-01`):**
  * Grounded in **Vertex AI Vector Search** course materials, **Dronacharya AI (Gemini Flash)** responds in the learner's preferred language using Socratic step-by-step guidance.
* **SRS-FR-015 (Exam Lockout Guardrail — Maps to `BR-AI-01`, `BR-EXM-03`):**
  * `POST /api/v1/ai/tutor/ask` shall immediately return `HTTP 403 Forbidden (AI_LOCKED_DURING_EXAM)` if the user has an active `IN_PROGRESS` exam session.
* **SRS-FR-016 (WhatsApp & Gmail Event Workflows — Maps to `BR-INT-01`, `BR-INT-02`):**
  * Domain events published to **Google Cloud Pub/Sub** trigger automated **Gmail API** emails and **WhatsApp Business Cloud API** notifications to students and linked K–12 parents.
* **SRS-FR-017 (Offline-First Mobile App — Maps to `BR-APP-02`):**
  * **Flutter** Android & iOS apps cache lessons and `SELF_QUIZ` attempts locally in encrypted SQLite/Firestore and auto-sync when connectivity returns.
* **SRS-FR-018 (Windows & macOS Desktop Widgets — Maps to `BR-APP-03`):**
  * Native **Windows 11** and **macOS WidgetKit** companions poll `/api/v1/widgets/summary` to display deadlines, CGPA, daily Sanskrit Shloka, and scholarship status.

---

## 3. Non-Functional Requirements
* **SRS-NFR-001 (Latency — Maps to `BR-NFR-02`):** Global p95 API response time **< 250ms** via Google Cloud Anycast Load Balancer + Cloud CDN.
