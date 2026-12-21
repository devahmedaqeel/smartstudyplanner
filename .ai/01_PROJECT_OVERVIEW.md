# 01 — Project Overview: Smart Study Planner with AI Recommendations

## 1. Background & Context

The **Smart Study Planner with AI Recommendations** is a software engineering Final Year Project (FYP) developed at the **Department of Software Engineering, University of Kotli Azad Jammu and Kashmir**.

- **Authors:** Shahzaib Jameel (Roll No. 06), Ahsan Faryad (Roll No. 10)
- **Supervisor:** Mr. Saim Qureshi
- **Proposal Date:** February 16, 2026
- **Target Completion:** December 2026

---

## 2. Problem Statement

University and college students face intense academic workloads, balancing multi-subject coursework, recurring assignments, semester exams, and final year projects. 

Existing tools (standard to-do lists, generic digital calendars) present critical limitations:
1. **Passive Tracking:** They act as passive repositories of deadlines without assessing whether the allocated time is mathematically sufficient to master the material.
2. **Delayed Realization of Deficits:** Students often realize they are unprepared for an examination only days or hours before the exam date, when meaningful recovery is impossible.
3. **Cognitive Overload in Prioritization:** Students struggle to objectively decide which subject or topic requires immediate focus given varying task difficulties, approaching deadlines, and past performance.
4. **Lack of Actionable Corrective Planning:** When study sessions are missed or mock test scores are poor, conventional tools do not reschedule or restructure the remaining time to safeguard exam readiness.

---

## 3. Project Objectives

The project aims to solve the problems above through an intelligent, proactive, and resilient web-based academic companion:

1. **Automated Intelligent Scheduling:** Intelligently organize tasks into daily and weekly schedules factoring in task difficulty, deadlines, estimated effort, and available student study windows.
2. **AI Study Risk & Readiness Radar (Core Innovation):** Provide real-time visibility into exam preparedness by computing a **Readiness Score (0–100%)** and classifying risks into **Low, Medium, and High**.
3. **Explainable Diagnostics:** Transparently articulate the exact factors contributing to preparation deficits (e.g., missed sessions, heavy remaining high-difficulty topics, low mock test scores, insufficient lead time).
4. **Automated Recovery Planning:** Dynamically formulate step-by-step recovery plans (rescheduled focused sessions, review sprints, practice tests) to de-escalate high-risk subjects before exams arrive.
5. **High Reliability & Deterministic Fallback:** Ensure that all primary planner capabilities and baseline risk calculations operate reliably even when third-party AI APIs are unreachable or offline.

---

## 4. Target User Personas

| Persona | Academic Stage | Primary Needs & Pain Points |
|---|---|---|
| **Undergraduate Student** | Semester 1–6 | Manages 5–6 concurrent courses, lab reports, and midterms. Needs a balanced daily schedule and alerts when falling behind in hard subjects. |
| **Final-Year Project (FYP) Student** | Semester 7–8 | Balances research, thesis documentation, coding milestones, and defense preparation alongside elective subjects. |
| **Exam Aspirant / Competitive Student** | Pre-exam sprint | Needs readiness estimations, mock quiz score tracking, and aggressive recovery sprint plans to achieve target GPA/test scores. |

---

## 5. Scope & Boundary Conditions

### In-Scope:
- User registration, authentication, role-based access (admin & student), and capacity management.
- Centralized Global System Settings (`settings` table with global template and controller injection).
- Multi-subject curriculum management, topic/task tracking, and exam definitions.
- Priority scoring calculation and smart interactive local calendar.
- AI-driven study recommendations and study session logging with missed session detection.
- Dual-Engine AI Integration (OpenAI GPT-4o-mini with offline deterministic fallback).
- AI Study Risk & Readiness Radar (Readiness scoring, risk classification, factor attribution).
- Recovery plan generator and adaptive calendar rescheduling.
- 100% Offline-safe architecture with deterministic heuristic fallbacks (zero CDN / external API dependency).

### Out-of-Scope (Non-Goals):
- No external cloud calendar APIs (Google Calendar sync removed to guarantee 100% offline autonomy for viva/defense).
- No separate standalone quiz management table (comprehension tracking consolidated directly into topic confidence ratings).
- No physical biometric/hardware sensors (strictly software-based academic behavioral analysis).
- No medical, psychiatric, or clinical stress diagnosis (academic planning focus only).
- Not a general Learning Management System (LMS) replacement (does not host course videos or teacher gradebooks).

