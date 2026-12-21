# 04 — Data Flows & Student Journeys

This document outlines the operational lifecycles, user journeys, and data state transitions in the **Smart Study Planner**.

---

## Journey 1: Student Onboarding & Academic Setup

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant UI as Frontend Interface
    participant Logic as Planner & Logic Engine
    participant DB as Storage Layer

    Student->>UI: Register / Log In
    UI->>Logic: Authenticate & Retrieve Profile
    Logic-->>UI: Return Auth Token & Profile State
    
    Student->>UI: Define Study Preferences (Daily Target Hours, Peak Study Times)
    UI->>Logic: Save Preferences
    Logic->>DB: Store User Preferences
    
    Student->>UI: Add Subjects (e.g. Data Structures, Software Engineering)
    UI->>Logic: Create Subject Records
    Logic->>DB: Persist Subjects
    
    Student->>UI: Add Tasks & Upcoming Exams with Deadlines & Topics
    UI->>Logic: Create Tasks & Exam Entities
    Logic->>Logic: Run Initial Prioritization Algorithm
    Logic->>DB: Persist Tasks & Initial Schedules
    Logic-->>UI: Render Populated Dashboard & Calendar
```

---

## Journey 2: Daily Study & Execution Loop

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant UI as Frontend Interface
    participant Planner as Prioritization & Calendar Engine
    participant Tracker as Session Tracker

    Student->>UI: Open Dashboard for Daily Agenda
    UI->>Planner: Fetch Today's Scheduled Blocks & Recommendations
    Planner-->>UI: Display Ranked Tasks & Scheduled Study Blocks
    
    Student->>UI: Start Study Block ("Data Structures: Trees - 45m")
    UI->>Tracker: Mark Session "In Progress"
    
    alt Student Finishes Successfully
        Student->>UI: Complete Session & Mark Task Done
        UI->>Tracker: Record Actual Study Time & Mark Completed
        Tracker->>Planner: Trigger Recalibration of Remaining Daily Workload
        Planner-->>UI: Update Progress Percentage & Next Recommended Task
    else Session Abandoned or Expired
        Tracker->>Tracker: Detect Window Expiry Without Completion
        Tracker->>Tracker: Mark Session as "MISSED"
        Tracker->>UI: Trigger Reschedule Notification
    end
```

---

## Journey 3: Exam Risk & Recovery Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant UI as Risk Radar View
    participant Radar as Risk & Readiness Radar Engine
    participant AI as Dual-Engine / AI Service
    participant Calendar as Smart Calendar

    Student->>UI: Navigate to Exam Preparation / Risk Radar
    UI->>Radar: Request Risk Assessment for Exam
    Radar->>Radar: Calculate Readiness Score (0-100%)
    Radar->>Radar: Determine Risk Level (Low, Medium, High)
    Radar->>Radar: Extract Root-Cause Risk Factors
    
    opt If Risk is Medium or High
        Radar->>AI: Synthesize Structured Recovery Plan (Dual-Engine)
        AI-->>Radar: Return Step-by-Step Action Items
    end
    
    Radar-->>UI: Display Readiness Gauge, Risk Factors, and Recovery Actions
    
    Student->>UI: Click "Apply Recovery Plan"
    UI->>Calendar: Insert Rescheduled Sessions & Priority Reallocations
    Calendar-->>UI: Updated Weekly Schedule Confirmed
```

---

## Journey 4: Continuous Reassessment & Performance Feedback

```mermaid
flowchart LR
    A[Mock Test Taken / Quiz Score Logged] --> B[Log Quiz Score & Weak Topics]
    B --> C[Radar Engine Re-evaluates Readiness Score]
    C --> D{Is Score Improved?}
    D -->|Yes| E[De-escalate Risk Level e.g., High to Medium]
    D -->|No / Deficit Persists| F[Issue Targeted Revision Drill & Update Recovery Plan]
    E --> G[Update Dashboard Analytics]
    F --> G
```

---

## Journey 5: State Transition Reference

### Task State Machine
```
[Created] ───► PENDING ───► IN_PROGRESS ───► COMPLETED
                 │               │
                 ▼               ▼
              OVERDUE ◄──────────┘
```

### Study Session State Machine
```
[Scheduled] ───► IN_PROGRESS ───► COMPLETED
     │                │
     ▼                ▼
   MISSED ◄───────────┘
     │
     └───► RESCHEDULED (via Recovery Plan)
```

### Exam Risk State Machine
```
              ┌─────────► LOW RISK (Score >= 75%)
              │
[Assessed] ───┼─────────► MEDIUM RISK (Score 50% - 74%)
              │
              └─────────► HIGH RISK (Score < 50%) ───► Recovery Plan Triggered
```
