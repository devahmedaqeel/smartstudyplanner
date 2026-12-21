# 02 — Feature Specifications & Business Logic

This document details each functional capability of the **Smart Study Planner**, specifying the operational concepts, inputs, processing logic, outputs, business rules, schema columns, and edge cases.

---

## Module 1: User & Authentication Management (`FR-01`)

### 1.1 Overview
Provides secure user onboarding, authentication, session management, administrative control, and individual study profile configuration.

### 1.2 User Profile Schema & Configuration
Each user account in `users` table contains:
- **`role`:** `'admin'` (System Administrator) or `'student'` (Enrolled User).
- **`status`:** Account operational status (`1` = Active, `0` = Suspended / Inactive).
- **`preferred_daily_hours`:** Baseline study capacity available per day (float, default `3.0` hours).
- **`preferred_timeslot`:** Peak productivity window (`'Morning'`, `'Afternoon'`, `'Evening'`, `'Night'`).
- **`session_duration_minutes`:** Default focused block size (integer, default `45` minutes).
- **`pace_factor`:** Cognitive assimilation rate (float, default `1.0`).
- **`max_daily_capacity_hours`:** Burnout ceiling; maximum total study hours allowed in one day (float, default `6.0` hours).
- **`created_at` & `updated_at`:** Record audit timestamps.

### 1.3 Business Rules & Edge Cases
- **Data Isolation:** A student can strictly query or modify only their own data.
- **Role-Based Access Control:** Routes are protected via tier-specific middlewares (`@admin_required` for `/admin/*`, student auth guards for `/app/*`).
- **Administrative Account Control:** Administrators can toggle student active/suspended status and perform direct password resets.
- **Password Security:** Salted and hashed credentials using Werkzeug `generate_password_hash`; plaintext passwords are never stored.

---

## Module 2: Subjects & Curriculum Management (`FR-02`)

### 2.1 Overview
Represents academic courses (e.g., *Data Structures*, *Calculus*, *Operating Systems*) belonging to a student.

### 2.2 Schema & Key Properties (`subjects`)
- **`name` & `code`:** Course title (e.g. *"Data Structures & Algorithms"*) and course code (e.g. *"CS-201"*).
- **`color_accent`:** Hex color code (e.g. `"#4e73df"`) used across the calendar and analytics for instant visual distinction.
- **`credit_hours`:** Academic credit weight (integer, default `3`).
- **`difficulty_baseline`:** Subject baseline difficulty rating (`1` to `5`).
- **`weekly_target_hours`:** Target hours allocation per week (float, default `5.0`).
- **`target_grade`:** Target academic letter grade (e.g. `'A'`, `'A+'`, `'B'`).
- **`status`:** Record lifecycle status (`1` = Active, `0` = Archived).
- **`created_at` & `updated_at`:** Audit timestamps.

### 2.3 Business Rules
- Archiving or deleting a subject cascades cleanly to associated active tasks, past sessions, and upcoming exams.
- Summary metrics (total tasks, completion rate, overdue tasks) recalculate automatically upon subject modifications.

---

## Module 3: Task & Topic Management (`FR-03`)

### 3.1 Overview
Tasks represent concrete study objectives: reading chapters, coding assignments, writing lab reports, or revision blocks.

### 3.2 Schema & Key Attributes (`tasks`)
- **`title` & `description`:** Action-oriented summary and detailed notes.
- **`subject_id`:** Mandatory foreign key linking to an existing Subject.
- **`exam_id`:** Optional foreign key linking directly to an upcoming examination.
- **`deadline`:** Target timestamp by which the task must be completed.
- **`estimated_duration_minutes`:** Anticipated duration (default `60` minutes).
- **`actual_duration_minutes`:** Cumulative time logged across completed study sessions (default `0`).
- **`difficulty`:** Cognitive load rating (`'EASY'`, `'MEDIUM'`, `'HARD'`).
- **`priority`:** Dynamic importance level (`'LOW'`, `'MEDIUM'`, `'HIGH'`).
- **`prior_knowledge`:** Initial familiarity level (`'NONE'`, `'BASIC'`, `'INTERMEDIATE'`).
- **`importance_weight`:** Strategic multiplier for exam syllabus impact (default `1.0`).
- **`confidence_rating`:** Self-assessed mastery rating (`1` to `5`, default `0`).
- **`revision_count`:** Number of completed spaced revision iterations (default `0`).
- **`task_status`:** Lifecycle state (`'PENDING'`, `'IN_PROGRESS'`, `'COMPLETED'`, `'OVERDUE'`).
- **`completed_at`:** Completion timestamp recorded when finished.
- **`status`:** Active/Deleted flag (`1` = Active, `0` = Soft Deleted).
- **`created_at` & `updated_at`:** Audit timestamps.

### 3.3 Business Rules & Edge Cases
- **Automatic Overdue Detection:** If `Current_Time > Deadline` and `task_status != 'COMPLETED'`, status transitions automatically to `'OVERDUE'`.
- **Completion Trigger:** Marking a task as completed updates the subject's overall progress percentage and updates the exam readiness metrics.

---

## Module 4: Smart Prioritization Engine (`FR-04`)

### 4.1 Overview
Automatically determines whether a task has **LOW**, **MEDIUM**, or **HIGH** priority based on objective urgency, difficulty, and approaching exam proximity.

### 4.2 Prioritization Factors
1. **Time Urgency Factor ($U$):** Calculated from days remaining until deadline.
   - $\le 2$ days: Critical urgency.
   - $3 - 5$ days: High urgency.
   - $6 - 10$ days: Moderate urgency.
   - $> 10$ days: Low urgency.
2. **Difficulty Factor ($D$):**
   - `HARD`: Higher cognitive demand, requires earlier buffer time.
   - `MEDIUM`: Moderate weight.
   - `EASY`: Low weight.
3. **Effort Requirement ($E$):** Tasks requiring $> 3$ hours receive higher priority weighting than short 30-minute tasks.
4. **Exam Linkage:** Tasks directly tied to an approaching exam receive priority amplification.

### 4.3 Priority Classification Logic
- **HIGH Priority:** Near deadline ($\le 3$ days) OR (approaching exam within 7 days AND difficulty `MEDIUM`/`HARD`) OR already `OVERDUE`.
- **MEDIUM Priority:** Moderate deadline (4–7 days) with `MEDIUM`/`HARD` difficulty, or near deadline with `EASY` difficulty.
- **LOW Priority:** Far deadline ($> 7$ days) with `EASY`/`MEDIUM` difficulty.

---

## Module 5: Smart Study Calendar & Missed Session Tracker (`FR-05`, `FR-13`)

### 5.1 Overview
Converts prioritized tasks into concrete daily and weekly study blocks respecting the student's `max_daily_capacity_hours`.

### 5.2 Schema & Key Attributes (`study_sessions`)
- **`user_id`, `subject_id`, `task_id`:** Relational entity bindings.
- **`title`:** Session block label.
- **`start_time` & `end_time`:** Scheduled time window.
- **`duration_minutes` & `actual_duration_minutes`:** Planned vs. actual execution duration.
- **`session_status`:** `'SCHEDULED'`, `'IN_PROGRESS'`, `'COMPLETED'`, `'MISSED'`.
- **`focus_rating`:** Productivity rating logged by student (`1` to `5`).
- **`distraction_level`:** Level of environment distraction (`'LOW'`, `'MEDIUM'`, `'HIGH'`).
- **`energy_level`:** Student mental energy (`'LOW'`, `'MEDIUM'`, `'HIGH'`).
- **`notes`:** Personal revision notes and key insights.
- **`status`:** Active flag (`1` = Active, `0` = Cancelled).
- **`created_at` & `updated_at`:** Audit timestamps.

### 5.3 Missed Session Tracking (`FR-13`)
- A session is marked `MISSED` if its scheduled end time has passed and the student did not complete it.
- **Impact on AI Radar:** Every missed session directly feeds into the **Risk & Readiness Radar** as a negative adherence factor ($A$), increasing risk score and triggering adaptive recovery rescheduling.

---

## Module 6: Exam Preparation Module (`FR-08`)

### 6.1 Overview
Provides targeted exam management where subjects, syllabus tasks, weightage, and milestone countdowns converge.

### 6.2 Schema & Key Attributes (`exams`)
- **`title`:** Assessment title (e.g., *"Midterm Exam"*, *"Final Theory Assessment"*).
- **`exam_type`:** Assessment category (`'MIDTERM'`, `'FINAL'`, `'LAB_VIVA'`, `'QUIZ'`).
- **`exam_date`:** Assessment date and start time.
- **`target_score_percentage`:** Student's target goal (float, default `85.0%`).
- **`weightage_in_course`:** Percentage contribution to total course grade (float, default `40.0%`).
- **`status`:** Assessment lifecycle state (`1` = Active/Upcoming, `0` = Completed).
- **`created_at` & `updated_at`:** Audit timestamps.

---

## Module 7: Calibration & Comprehension Tracking (Consolidated Architecture)

### 7.1 Overview
Objective evaluation of preparation requires measuring actual comprehension rather than merely tracking elapsed time. 

### 7.2 Consolidated Architecture Rule
To eliminate redundant tables while preserving 100% calibration capability:
- The standalone `quiz_results` table was **consolidated directly into task and assessment attributes**:
  - `tasks.confidence_rating`: 1–5 comprehension level per topic.
  - `tasks.prior_knowledge`: Baseline familiarity (`NONE`, `BASIC`, `INTERMEDIATE`).
  - `tasks.revision_count`: Spaced repetition tracking.
  - `risk_assessments.confidence_average`: Aggregated student comprehension score across all topics under an exam.
- This feeds directly into the AI Risk Radar calibration parameter without requiring separate mock quiz management overhead.

---

## Module 8: Progress Analytics & Visual Reporting (`FR-07`)

### 8.1 Overview
Delivers transparent visibility into past productivity, current standing, and forward-looking momentum using local, offline Chart.js / SB Admin analytics.

### 8.2 Metrics Displayed
- **Completion Rate:** Percentage of assigned tasks completed per subject and overall.
- **Planned vs. Actual Study Hours:** Visual bar chart comparing scheduled commitment against logged execution.
- **Overdue Task Backlog:** Trend chart showing whether overdue work is accumulating or declining.
- **Session Adherence Ratio:** Percentage of scheduled sessions completed on time vs. missed.

---

## Module 9: AI Study Recommendations (`FR-06`)

### 9.1 Overview
Delivers contextual, actionable recommendations on the student's dashboard:
- *"Focus on Chapter 4 of Data Structures today — exam in 4 days and 2 topics remain incomplete."*
- *"You missed yesterday's Calculus session. Dedicate a 45-minute revision block today between 4:00 PM and 5:00 PM."*

### 9.2 Fallback Mechanism (`NFR-05`)
- **When external AI service is available:** Generates personalized natural-language advice.
- **When external AI service is unconfigured/offline:** Predefined deterministic heuristics generate rule-based advice from the student's highest-priority backlog items with zero downtime.

---

## Module 10: System Notifications & 100% Offline Autonomy (`FR-16`)

### 10.1 Notifications (`notifications`)
- **Imminent Deadline:** Alert 24 hours and 3 hours prior to task deadline.
- **Missed Session Alert:** Notification prompting the student to reschedule an abandoned study block.
- **High Risk Alert:** Proactive warning when an exam drops into `HIGH_RISK` status.
- **Fields:** `title`, `message`, `type`, `is_read`, `link`, `status`, timestamps.

### 10.2 Offline Autonomy & Removed Features
- **External Google Calendar Cloud Sync (`FR-15`) was REMOVED:**
  - Reason: To ensure **100% offline-safe execution** during undergraduate viva defense and presentations, external cloud dependencies (such as Google OAuth and Google Calendar API) are excluded.
  - All calendar scheduling runs locally within the system.

---

## Module 11: Global Platform & System Settings (`FR-17`) (NEW)

### 11.1 Overview
Provides centralized platform-wide configuration stored in SQLite and injected globally into all templates and controllers.

### 11.2 Schema (`settings`)
- **`title`:** Platform title displayed in navbar brands, headers, and meta titles (default: *"Smart Study Planner"*).
- **`description`:** Platform description / academic tagline.
- **`email`:** Official contact and support email address.
- **`address`:** Department / Campus physical address.
- **`status`:** Platform operational status (`1` = Online/Active, `0` = Maintenance Mode).
- **`created_at` & `updated_at`:** Audit timestamps.

### 11.3 Global Injection & Architecture
- **Global Views:** Injected via `@app.context_processor` in `run.py`, making `{{ settings.title }}`, `{{ settings.email }}`, etc. globally available in all templates without controller boilerplate.
- **Controllers:** Cleanly retrieved anywhere via `Setting.get()` and updated via `Setting.update(...)`.
- **Admin Interface:** Fully configurable via `/admin/settings` (GET & POST) with audit timestamps.

---

## Module 12: Admin Dashboard Operational Cleanliness Rule

- **No Dead / Unadded Feature Cards:** The Admin Dashboard strictly renders metrics for implemented features (Total Students, Active Accounts, Suspended Accounts, Administrators, Real-Time Student Directory).
- Un-implemented feature cards (e.g. mock subjects or mock radar overviews) are kept off the dashboard until those features are fully built and operational.

