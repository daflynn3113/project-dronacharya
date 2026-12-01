# Business Requirements Document (BRD)
**Project Name:** Project Dronacharya  
**Document ID:** DRONA-BRD-001  
**Version:** 1.1 (Final Baseline)  
**Owner & Founder:** David A. Flynn  
**Headquarters:** India (Global Multi-Continent Operations)  

---

## 1. Executive Summary & Vision
### 1.1 Business Purpose
Project Dronacharya is a globally accessible, 100% proprietary, cloud-native Learning Management System (LMS) and AI Tutoring/Proctoring platform built on **Google Cloud Platform (GCP)**. It serves learners across **all continents**—including the Global South, Asia, North America, South America, Europe, UK, Africa, Australia, and New Zealand—delivering high availability, low-latency global response times, and automatic concurrent user load balancing.

### 1.2 Core Mission & Philosophy
* **Education as a Fundamental Human Right:** All course instruction, Open Educational Resources (OER), self-assessments, peer discussions, and foundational AI tutoring are **100% tuition-free ($0)** for every human being globally.
* **Age-Agnostic Open Schooling (`BR-AGE-01`):** Age is never a barrier to learning. Any human being of any age with the will to learn may enroll in foundational K–12 literacy/numeracy up through undergraduate, graduate, and classical knowledge tracks.
* **Dignity & High Employability (`BR-EMP-01`):** Every completed milestone issues cryptographically verifiable, QR-coded competency credentials aligned with global employability standards so learners gain confidence, self-respect, and job-ready skills.
* **Merit & Need-Based Scholarship Ecosystem:** Modeled after the *University of the People (UoPeople)*, students only pay modest, Purchasing Power Parity (PPP)-adjusted administrative/proctoring fees for verified final exams or credentials. Deserving students can apply for **100% Full Scholarships** that waive all assessment fees, maintained automatically so long as the student sustains a **CGPA ≥ 2.0 on a 4.0 scale**.
* **100% Proprietary IP:** Built entirely with proprietary code (zero AGPLv3/copyleft obligations) to guarantee exclusive intellectual property ownership and future acquisition/exit readiness.

---

## 2. Corporate, Legal & Monetization Strategy
### 2.1 Corporate Structure & Global Footprint
* **BR-CORP-01 (Parent Entity — India HQ):** Incorporated as a pure **For-Profit Private Limited Company in India** (DPIIT Startup India recognized) housing the Global Head Office, core R&D, IP ownership, and administrative operations. Strictly zero NGO/Section 8 involvement.
* **BR-CORP-02 (Global Subsidiaries):** Phased incorporation of Wholly Owned Subsidiaries across key continents—specifically **Australia (Pty Ltd)** (serving Oceania and supporting the founder's long-term Australian residency/retirement pathway), **North America (Delaware C-Corp)**, **Europe/UK**, and regional hubs in **Africa and Latin America**.

### 2.2 Self-Sustaining Revenue & Cross-Subsidy Model (Ad-Free)
* **BR-FIN-01 (Zero Third-Party Ads):** The platform must contain **zero** Google Ads or third-party ad networks to ensure strict child-privacy compliance (COPPA, GDPR-K, India DPDP Act) and distraction-free learning.
* **BR-FIN-02 (B2B Institutional SaaS):** Private K–12 schools, coaching academies, and universities in developed markets pay recurring SaaS subscriptions for private, white-labeled multi-tenant campuses.
* **BR-FIN-03 (PPP Assessment & Credential Fees):** Non-scholarship students pay localized, PPP-adjusted fees strictly for AI-proctored final exams and cryptographically verified transcripts/certificates.
* **BR-FIN-04 (Corporate Named Scholarships):** Global employers sponsor cohort scholarships for students in developing nations in exchange for verified graduate talent-pipeline access.
* **BR-FIN-05 (Automated Scholarship Cross-Subsidy):** A configurable percentage (default: 25%) of net B2B SaaS and paid credential revenue is automatically allocated to the internal `Scholarship_Pool` to fund 100% fee waivers, cloud hosting, staff salaries, and founder compensation.

---

## 3. Stakeholder Personas & Role-Based Access
* **BR-ROLE-01 (Students / Lifelong Learners):** Enroll in tuition-free K–12, UG, PG, or IKS courses at any age, consume OER content, take self/graded quizzes, participate in peer forums, interact with Dronacharya AI, apply for scholarships, and take AI-proctored exams.
* **BR-ROLE-02 (Teachers / Tutors / Faculty):** Author or curate OER course modules, configure rubrics, oversee AI-assisted grading, monitor student integrity alerts, and host live/recorded sessions.
* **BR-ROLE-03 (Parents / Guardians):** Linked to K–12 minor student accounts (`age < 18`) to view real-time attendance, assignment deadlines, grades, and receive automated WhatsApp/Gmail progress digests.
* **BR-ROLE-04 (Institutional Admins):** Manage private B2B school/university tenants, custom domains, local faculty, and grading scales.
* **BR-ROLE-05 (Global Super Admins):** Manage global platform operations, scholarship pool allocations, regional data compliance, and B2B billing from the India Head Office.

---

## 4. Core Functional Requirements
### 4.1 Country-Specific K–12, Higher Ed & Classical Indian Knowledge Systems (IKS)
* **BR-K12-01 (Country-Tailored K–12 Curriculum):** Support K–12 schooling localized by country (e.g., India NCERT/NEP 2020, USA Common Core, UK National Curriculum/GCSE, Australia ACARA) with local grade labels, school calendars, and grading scales, decoupled from chronological age so adults can complete school-level education without age restrictions.
* **BR-HED-01 (Technical & Non-Technical Degrees):** Support credit-based Undergraduate and Graduate programs across Technical (B.Sc. CS, B.Tech, BCA, M.Sc.) and Non-Technical (B.A., B.Com, BBA, MBA, M.A.) disciplines.
* **BR-IKS-01 (Sanskrit, Vedas, Epics & Ancient Indian Sciences):** Dedicated curriculum modules and specialized tools for **Sanskrit** (Devanagari with Vedic Swara accents + IAST + pronunciation/chanting coach), the **4 Vedas (Rig, Yajur, Sama, Atharva)**, **Upanishads**, **Puranas**, **The Ramayana**, **The Mahabharata**, and **Ancient Indian Sciences** (Jyotisha/Astronomy & Astrology, Vedic Mathematics, Ayurveda, Vastu).
* **BR-LMS-01 (Zero-Bandwidth OER Architecture):** Embed public Open Educational Resources (YouTube Data API, MIT OCW, OpenStax, NPTEL) alongside lightweight rich-text lessons and offline packets for low-bandwidth regions in the Global South.
* **BR-LMS-02 (Multi-Tenant Isolation):** Strictly segregate `PUBLIC_FREE` global campuses from `PRIVATE_B2B` institutional workspaces.

### 4.2 Assessments, Quizzes & AI Exam Proctoring
* **BR-EXM-01 (Assessment Suite):** Support ungraded self-quizzes, timed graded quizzes, randomized question banks, assignments, and peer-graded essays with AI rubric moderation.
* **BR-EXM-02 (Code of Conduct Enforcement):** Require digital acceptance of an Academic Honor Code prior to unlocking any graded assessment or exam.
* **BR-EXM-03 (Lightweight Browser AI Proctoring):** Provide an in-house, low-bandwidth AI proctoring engine (client-side computer vision/MediaPipe + browser lockdown listeners) detecting multi-face presence, gaze anomaly, and tab switching without expensive human proctors.

### 4.3 Automated Scholarship & CGPA Eligibility Engine
* **BR-SCH-01 (Digital Scholarship Application):** Allow deserving students to apply for 100% assessment-fee waivers.
* **BR-SCH-02 (Automated Term-End CGPA Renewal):** At the end of every academic term, an automated job evaluates each scholarship holder’s Cumulative GPA. Students maintaining **CGPA ≥ 2.0 / 4.0** automatically retain their 100% fee waiver; students falling below 2.0 enter a one-term probation workflow.

### 4.4 AI Tutoring, Multilingual Localization & Integrations
* **BR-AI-01 (Socratic RAG AI Tutor — "Dronacharya AI"):** Course-aware AI Tutor powered by Google Vertex AI / Gemini grounded strictly in the course syllabus. Guides students step-by-step without giving direct answers and locks automatically during active proctored exams.
* **BR-LOC-01 (Global Multi-Language & RTL Support):** Support 30+ global languages with Right-to-Left (RTL) UI rendering and real-time AI translation.
* **BR-INT-01 (Google & YouTube Ecosystem):** Native Google Sign-In (Firebase Auth), Google Drive assignment integration, Gmail transactional alerts, and YouTube lecture streaming.
* **BR-INT-02 (WhatsApp Business Automation):** Automated event-driven WhatsApp alerts to students and K–12 parents for exam schedules, grade releases, and scholarship updates.

### 4.5 Multi-Platform Client Applications & OS Widgets
* **BR-APP-01 (Web Portal):** Responsive web app optimized for low-end devices and 2G/3G fallback speeds.
* **BR-APP-02 (Native Mobile Apps — Android & iOS):** Offline-first mobile apps with local caching and background sync.
* **BR-APP-03 (Desktop OS Widgets — Windows & macOS):** Native desktop widgets displaying upcoming assignment deadlines, CGPA, daily Shloka, and scholarship status.

---

## 5. Non-Functional Requirements (Google Cloud Architecture)
* **BR-NFR-01 (High Availability):** **99.95% minimum uptime** across all continents via multi-region Google Cloud deployment.
* **BR-NFR-02 (Global Load Balancing & Low Latency):** **Google Cloud Anycast Global Load Balancing + Cloud CDN** with serverless auto-scaling (**Cloud Run**) achieving **< 250ms p95 API latency** globally.
* **BR-NFR-03 (Regional Data Residency):** Multi-region database partitioning (`asia-south1`, `europe-west1`, `australia-southeast1`, `us-central1`) complying with **India DPDP Act, GDPR, COPPA, and Australian APP**.
* **BR-NFR-04 (IP Governance):** 100% proprietary source code using only permissive dependencies (MIT/Apache 2.0) enforced by automated CI/CD license scanning.
