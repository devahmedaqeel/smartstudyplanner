# AI Agent Guide — Smart Study Planner with AI Recommendations

Welcome, AI Agent. This repository contains the **Smart Study Planner with AI Recommendations (Enhanced with AI Study Risk & Readiness Radar)**.

This document serves as your **primary operational context, domain mental model, and guardrail guide** when interacting with this repository.

---

## 1. Project Mission & Identity

- **Project Type:** Final Year Project (FYP) — Software Engineering (2026).
- **Core Problem:** Students struggle with time management, prioritizing competing deadlines, and—most critically—realizing they are unprepared for exams **too late** to recover.
- **Core Innovation:** Unlike ordinary task managers or calendars, this system features the **AI Study Risk & Readiness Radar**. It proactively evaluates exam preparedness, detects risk levels (*Low, Medium, High*), explains the exact factors causing risk (*Explainability*), and generates an actionable **Recovery Plan** before it is too late.
- **Strict Requirement:** The system must be fully functional even if external AI APIs fail (*Deterministic Fallback Architecture*).

---

## 2. Project Documentation Structure

Authoritative documentation is maintained under both `_docs/` and the dedicated `.ai/` directory for AI agents:

| Document | Purpose |
|---|---|
| [Smart_Study_Planner_New_SRS_with_TOC.md](file:///d:/Coding/python/Projects/SmartStudyPlanner/_docs/Smart_Study_Planner_New_SRS_with_TOC.md) | The baseline Software Requirements Specification (SRS). |
| [.ai/01_PROJECT_OVERVIEW.md](file:///d:/Coding/python/Projects/SmartStudyPlanner/.ai/01_PROJECT_OVERVIEW.md) | Problem statement, stakeholders, user personas, high-level scope. |
| [.ai/02_FEATURE_SPECIFICATIONS.md](file:///d:/Coding/python/Projects/SmartStudyPlanner/.ai/02_FEATURE_SPECIFICATIONS.md) | Comprehensive functional breakdown, business logic, inputs, outputs, and edge cases. |
| [.ai/03_AI_RISK_AND_READINESS_RADAR.md](file:///d:/Coding/python/Projects/SmartStudyPlanner/.ai/03_AI_RISK_AND_READINESS_RADAR.md) | Deep dive into the flagship feature: Readiness scoring, risk classification, explainability, and recovery workflows. |
| [.ai/04_DATA_FLOWS_AND_JOURNEYS.md](file:///d:/Coding/python/Projects/SmartStudyPlanner/.ai/04_DATA_FLOWS_AND_JOURNEYS.md) | End-to-end student journeys and state transformation diagrams. |

---

## 3. Core Domain Entities & Relationships

Understanding the relationships between domain entities is critical:

- **User:** Represents both students and administrators. Contains role (`admin`, `student`), account status (`status`: 1=active, 0=inactive/suspended), study capacity preferences (`preferred_daily_hours`, `preferred_timeslot`, `session_duration_minutes`, `pace_factor`, `max_daily_capacity_hours`), and timestamps.
- **Subject:** Academic course owned by a student. Contains `code`, `color_accent` (Hex for calendar/badges), `credit_hours`, `difficulty_baseline`, `weekly_target_hours`, `target_grade` (A, B, etc.), `status`, and timestamps.
- **Task / Topic:** Specific learning unit or syllabus chapter under a Subject (optionally linked to an Exam). Contains `difficulty` (EASY, MEDIUM, HARD), `priority` (LOW, MEDIUM, HIGH), `prior_knowledge` (NONE, BASIC, INTERMEDIATE), `importance_weight`, `confidence_rating` (1–5), `revision_count`, `task_status` (PENDING, IN_PROGRESS, COMPLETED, OVERDUE), `completed_at`, `status`, and timestamps.
- **Study Session:** A scheduled or logged block of time dedicated to a Task or Subject. Contains `session_status` (SCHEDULED, IN_PROGRESS, COMPLETED, MISSED), `focus_rating`, `distraction_level`, `energy_level`, `notes`, `status`, and timestamps.
- **Exam:** Formal assessment for a Subject with `exam_type` (FINAL, MIDTERM, etc.), `exam_date`, `target_score_percentage`, `weightage_in_course`, `status`, and timestamps.
- **Risk Assessment:** Flagship evaluation generated for an Exam containing **Readiness Score (0–100%)**, **Risk Level (Low, Medium, High)**, **Risk Factors (Explainability)**, `velocity_deficit_hours`, `uncovered_hard_topics_count`, `confidence_average`, `assessment_date`, `status`, and timestamps.
- **Recovery Plan:** Actionable mitigation plan synthesized when an exam is at risk. Contains `strategy_summary`, `recovery_actions` (JSON array of concrete steps), `daily_extra_hours_needed`, `ai_generated` (1=LLM, 0=Deterministic heuristic), `plan_status` (ACTIVE, COMPLETED, REJECTED), `status`, and timestamps.
- **Notification:** System alerts for approaching deadlines, missed study blocks, or high risk exams. Contains `title`, `message`, `type`, `is_read`, `link`, `status`, and timestamps.
- **Setting (NEW):** Global platform configuration table with fixed generic fields (`title`, `description`, `email`, `address`, `status`, timestamps). Automatically injected into all Jinja views globally via `@app.context_processor` and accessible in controllers via `Setting.get()`.

### Consolidated & Scoped-Out Features (MANDATORY AUDIT):
1. **Consolidated Quiz Results:** The standalone `quiz_results` table was consolidated into task-level confidence ratings (`confidence_rating` 1–5, `prior_knowledge`, `revision_count`) and exam risk assessments (`confidence_average`) for a cleaner, defense-friendly architecture.
2. **Removed External Google Calendar Sync:** In order to maintain **100% offline-safe viva/defense autonomy**, external Google Calendar cloud sync was scoped out in favor of self-contained local calendar session scheduling with zero external API dependencies.
3. **Cleaned Admin Dashboard (No Dead Mock Cards):** Unadded or un-implemented features (Subjects, Exams, Radar) were removed from Admin Dashboard cards and navigation until their respective modules are actually developed. Only real-time, functioning metrics (Students, Active/Suspended, Admins, Directory) are shown.

---

## 4. Key Agent Rules & Principles

1. **Documentation-First:** Do not write code or database scripts until documentation and features are fully agreed upon and verified.
2. **Explainability Over Black-Box:** The AI must never output an arbitrary score without explaining *why* (e.g., citing days remaining, completion rate, missed sessions, or quiz performance).
3. **Graceful Fallback:** Any AI-driven feature (recommendations, recovery plans) must possess a reliable, deterministic heuristic fallback if the external LLM API is unavailable or unconfigured.
4. **No Medical / Clinical Scope:** The system is an academic planner; it does not diagnose or assess psychological or medical conditions.
5. **Data Isolation:** All operations must be strictly scoped to the authenticated student.

---

## 5. Student Project Coding Standards (MANDATORY)

This project is an **undergraduate Final Year Project (FYP)**. All generated code MUST adhere to these strict simplicity rules:

1. **Simple & Understandable:** Do not write code in advanced, overly clever, or convoluted formats. Keep logic direct and clean.
2. **Viva & Defense Ready:** Any code written must be easy for undergraduate students to read, comprehend, and defend in front of project supervisors and external examiners.
3. **Avoid Over-Engineering:**
   - Avoid complex metaprogramming, obscure decorators, excessive design patterns, or heavy enterprise abstractions.
   - Use straightforward Flask patterns: clear blueprints, simple routes, standard functions, and explicit variable names.
4. **Well-Commented:** Every module, class, and route must include clear, friendly docstrings and inline comments explaining *what* it does and *why*.
5. **Standard Project Structure:** Stick to conventional Flask project layouts (`app/`, `templates/`, `static/`, `routes/`).
6. **No Test Files in Project:** Do NOT create test suites or test files (e.g., no `tests/` directory, no `test_*.py` files) in the codebase. Verification must be performed strictly by the AI agent internally (e.g., using temporary commands or scratch scripts in the artifact scratch directory).
7. **Theme & Static Asset Structure (MANDATORY):**
   - **Frontend / Landing Page:** Uses local assets located in `public/themes/landing/` (Bootstrap 5.3, custom light styling, local fonts and icons). Templates reside in `resources/views/landing/` extending `resources/views/layouts/landing/master.html`.
   - **App & Admin Panel:** The student dashboard and admin panel must use the **SB Admin** theme located in `public/themes/app/` (`css/sb-admin.css`, `js/sb-admin.js`, etc.).
   - **Zero External CDN URLs:** All CSS, JS, fonts, and icons must remain 100% offline-safe, stored locally, and linked using `url_for('static', filename=...)`. Never introduce external CDN links.

---

## 6. Three-Tier Application Architecture ('landing', 'app', 'admin', 'common') (MANDATORY)

The application consists of 3 distinct functional sub-applications, plus a shared common layer:

1. **`landing`**: Public marketing & landing frontend (e.g. `/`, `/about`, `/features`).
2. **`app`**: Student / User application & dashboard (when user mentions **`'app'`**, it strictly means the **Student App**!).
3. **`admin`**: Administrative dashboard & management portal (when user mentions **`'admin'`**, it strictly means the **Admin Panel**!).
4. **`common`**: Shared utilities, base helpers, middlewares, and common logic used across landing, app, and admin.

### Strict Directory Separation Rule:
Except for models, all components MUST be separated into dedicated subdirectories by type:

- **Routes (Separate Files Directly Under `routes/`):**
  - `routes/landing.py` — Landing page routes
  - `routes/app.py` — Student application routes
  - `routes/admin.py` — Admin panel routes
  - `routes/common.py` — Shared routes (e.g. health checks)
- **Controllers:**
  - `app/controllers/landing/`
  - `app/controllers/app/`
  - `app/controllers/admin/`
  - `app/controllers/common/`
- **Views (Templates):**
  - `resources/views/landing/`
  - `resources/views/app/`
  - `resources/views/admin/`
  - `resources/views/common/`
- **Middlewares:**
  - `app/middlewares/landing/`
  - `app/middlewares/app/`
  - `app/middlewares/admin/`
  - `app/middlewares/common/`
- **Services:**
  - `app/services/landing/`
  - `app/services/app/`
  - `app/services/admin/`
  - `app/services/common/`

### Models Exception (MANDATORY):
- **Models are NOT split by type**. All models remain unified and central under `app/models/` (`User`, `Subject`, `Exam`, `Task`, `StudySession`, `RiskAssessment`, `RecoveryPlan`, `Notification`, `Setting`).

### Core Layer (MANDATORY):
- **Core database & raw SQL helpers reside at the project root (`core/`):**
  - `core/__init__.py`
  - `core/extensions.py` (`db`, `query`, `query_one`, `execute`)
  - All models, scripts, migrations, and controllers import directly from `core` (e.g. `from core import db, query, query_one, execute`).

---

## 7. Feature-Based Directory Organization & Clean Workspace Rules (MANDATORY)

1. **Strict Feature-Based Subdirectories in Views:**
   - Never create loose template files directly under `resources/views/admin/` or `resources/views/app/`.
   - Every feature must strictly live in its dedicated subdirectory:
     - **Auth:** `resources/views/<tier>/auth/` (e.g., `login.html`, `register.html`)
     - **Dashboard:** `resources/views/<tier>/dashboard/` (e.g., `index.html`)
     - **Settings & Profile:** `resources/views/<tier>/setting/` (e.g., `profile.html`, `general.html`)
     - **Management / Domain Entities:** `resources/views/<tier>/<entity>/` (e.g., `users/`, `subjects/`, `exams/`, `sessions/`, `radar/`)
2. **Form Layout Rule:**
   - In form roots and container views, use `col-md-12` (avoid restrictive `col-md-10`) for clean, responsive layout.
3. **Immediate Removal of Extra & Obsolete Files:**
   - As features evolve, any redundant, obsolete, unused, or duplicate files must be deleted immediately.
   - Do not keep orphan files, dead routes, or unlinked templates for features that have not yet been implemented.
   - Keep the codebase clean, lean, and strictly aligned with current features.
