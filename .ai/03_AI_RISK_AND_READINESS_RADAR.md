# 03 — AI Study Risk & Readiness Radar (Core Feature Specification)

## 1. Objective & Innovation Overview

Conventional study planners answer: **"What task is on the calendar today?"**  
The **AI Study Risk & Readiness Radar** answers:
1. **"How prepared is the student for this specific examination right now?"** (Readiness Score: 0–100%)
2. **"Is the student on track, slipping, or in danger of failing?"** (Risk Level: Low, Medium, High)
3. **"Why is this subject at risk?"** (Explainability: Root causes based on student behavioral data)
4. **"What concrete actions must be taken right now to recover?"** (Recovery Plan: Adaptive rescheduling & targeted review)

```mermaid
flowchart TD
    subgraph Data_Inputs["Observable Student Data"]
        In1[Days Until Exam]
        In2[Topic / Task Completion Ratio]
        In3[Difficulty Distribution of Pending Tasks]
        In4[Study Pace & Actual vs. Estimated Time]
        In5[Missed Study Sessions]
        In6[Recent Quiz / Mock Test Scores]
    end

    subgraph Radar_Engine["AI Risk & Readiness Radar"]
        CalcScore[1. Readiness Score Calculation<br>0% - 100%]
        ClassRisk[2. Risk Level Classification<br>Low / Medium / High]
        ExtractFactors[3. Factor Attribution & Explainability<br>Identifies Top Risk Causes]
        SynthesizePlan[4. Recovery Plan Generation<br>Actionable Interventions]
    end

    subgraph Output_Actions["Student Dashboard & Actions"]
        OutRadar[Visual Radar Gauge & Metrics]
        OutWhy[Transparent 'Why at Risk?' Card]
        OutPlan[Interactive 1-Click Recovery Plan]
        OutSched[Updated Study Calendar]
    end

    Data_Inputs --> CalcScore
    CalcScore --> ClassRisk
    ClassRisk --> ExtractFactors
    ExtractFactors --> SynthesizePlan
    SynthesizePlan --> Output_Actions
    OutPlan -->|Student Accepts| OutSched
```

---

## 2. Multi-Factor Input Variables

The Radar evaluates 6 core dimensions:

| Input Factor | Symbol | Description | Data Source |
|---|---|---|---|
| **Days Remaining** | $T_{rem}$ | Calendar days between today and the scheduled exam. | Exam Entity |
| **Topic Completion Rate** | $C$ | Ratio of completed topics/tasks to total required syllabus topics. | Task Entity |
| **Remaining Difficulty Weight** | $W_{diff}$ | Proportion of remaining incomplete topics that are categorized as `HARD` or `MEDIUM`. | Task Entity |
| **Session Adherence Rate** | $A$ | Ratio of completed study sessions vs. total scheduled sessions (penalizing missed sessions). | Study Session Logs |
| **Workload Velocity Deficit** | $V_{def}$ | Required daily study hours to complete remaining tasks vs. student's maximum daily study capacity. | User Preferences + Tasks |

---

## 3. Mathematical Readiness Scoring Model

To guarantee **Explainability (`NFR-09`)** and **Deterministic Fallback (`NFR-05`)**, the baseline Readiness Score ($R \in [0, 100]$) is computed using a transparent, weighted formula:

$$R = \left( w_c \cdot C + w_a \cdot A - P_{urgency} - P_{diff} \right) \times 100$$

### 3.1 Weight Allocations (Baseline)
- **$w_c$ (Topic Completion Weight):** $0.65$ (Direct syllabus coverage progress)
- **$w_a$ (Session Adherence & Consistency Weight):** $0.35$ (Penalizes missed and postponed study blocks)


### 3.2 Penalties & Modifiers
- **Urgency Penalty ($P_{urgency}$):** If $T_{rem} \le 3$ days and $C < 0.60$, apply a sharp penalty ($\Delta = 0.15$) reflecting acute cramming danger.
- **Difficulty Penalty ($P_{diff}$):** If $> 50\%$ of remaining topics are rated `HARD`, apply a cognitive load penalty ($\Delta = 0.10$).
- **Bounding:** The resulting score is clamped between $0\%$ and $100\%$.

> **Insufficient Data Handling (`TC-R04`):** If an exam is newly created and no sessions or tasks have yet been tracked, the system avoids generating misleading artificial precision. It displays: *"Insufficient baseline data — log your first study session or topic to activate the Radar."*

---

## 4. Risk Level Classification

The system maps the computed Readiness Score and contextual stress signals into three actionable tiers:

| Risk Level | Score Range | Key Triggers & Symptoms | System Response |
|---|---|---|---|
| 🟢 **LOW RISK** | $75\% \le R \le 100\%$ | High completion rate, good session attendance, solid mock test scores, steady pace. | Positive reinforcement, maintenance review recommendations, normal schedule. |
| 🟡 **MEDIUM RISK** | $50\% \le R < 75\%$ | Moderate backlog, 1–2 missed sessions, or mediocre quiz scores with moderate time remaining. | Early warning alert, prompt to reallocate weekend hours, priority adjustment. |
| 🔴 **HIGH RISK** | $0\% \le R < 50\%$ | Exam within 7 days with $< 50\%$ completion, recurring missed sessions, or weak mock results. | High-priority banner, root-cause explainability breakdown, mandatory **Recovery Plan** generation. |

---

## 5. Explainability Framework ("Why is this at Risk?")

Black-box scores erode student trust. The radar generates plain-language, evidence-based causal explanations by identifying the top negative contributors:

### Factor Attribution Rules:
1. **Missed Sessions:**
   - *Trigger:* $\ge 2$ missed sessions within the past 7 days.
   - *Explanation:* *"You missed 2 scheduled study blocks this week, accumulating a 3.5-hour preparation backlog."*
2. **Workload Velocity Deficit:**
   - *Trigger:* Required hours per day $> 1.5 \times$ preferred daily study limit.
   - *Explanation:* *"You need 4.2 hours/day to cover the remaining syllabus before Friday, which exceeds your target capacity of 2.5 hours/day."*
3. **Hard Topic Clustering:**
   - *Trigger:* Majority of incomplete tasks are rated `HARD`.
   - *Explanation:* *"70% of your remaining topics (e.g., Dynamic Programming, Graph Algorithms) are rated Hard and require dedicated revision buffers."*
4. **Comprehension Gap:**
   - *Trigger:* Quiz score $< 60\%$.
   - *Explanation:* *"Recent mock test score (48%) indicates conceptual gaps in Week 3 & 4 topics."*

---

## 6. Recovery Plan Generator (`FR-12`)

When an exam is flagged as **Medium** or **High** risk, the system generates a structured, multi-step **Recovery Plan**:

### 6.1 Recovery Strategies
1. **Triage & Pruning:** Focus on high-yield, high-difficulty topics first; defer non-critical low-priority reading.
2. **Buffer Injection:** Propose redistributing missed study hours into upcoming open slots or weekend blocks.
3. **Active Recall / Mock Test Sprint:** Schedule dedicated 30-minute practice recall blocks instead of passive re-reading.
4. **Micro-Session Splitting:** Break overwhelming 3-hour blocks into 45-minute focused sprints to overcome student procrastination.

### 6.2 Example Recovery Plan Output
```json
{
  "exam_id": "exam-cs301-midterm",
  "current_risk_level": "HIGH",
  "readiness_score": 42.0,
  "top_risk_factors": [
    "Exam in 5 days with 58% of syllabus incomplete",
    "2 study sessions missed in the last 48 hours",
    "Last quiz score was 45% on Trees and Graphs"
  ],
  "recovery_actions": [
    {
      "step": 1,
      "action": "Urgent Reschedule",
      "detail": "Allocate 2 catch-up sessions (90 mins each) on Saturday and Sunday morning."
    },
    {
      "step": 2,
      "action": "High-Yield Focus",
      "detail": "Prioritize 'Binary Search Trees' and 'Dijkstra Algorithm' before moving to minor concepts."
    },
    {
      "step": 3,
      "action": "Knowledge Check",
      "detail": "Take a 20-minute mock quiz on Sunday evening to verify score recovery above 65%."
    }
  ]
}
```

### 6.3 1-Click Schedule Application
The student can click **"Apply Recovery Plan"**, which automatically inserts the suggested recovery blocks into the **Smart Calendar** without manual data entry.

---

## 7. Dual-Engine Resilience & Fallback Design (`NFR-05`, `TC-R05`)

```mermaid
flowchart TD
    Req[Trigger Risk Assessment & Recovery Plan] --> EvalFormula[Run Deterministic Scoring & Factor Extraction]
    EvalFormula --> CheckAI{Is External AI API<br>Configured & Reachable?}
    
    CheckAI -->|Yes| LLMPrompt[Prompt AI with Student Metrics & Extracted Factors]
    LLMPrompt --> LLMResponse[Receive Rich Natural Language Plan & Advice]
    LLMResponse --> DeliverPlan[Deliver Final Assessment]
    
    CheckAI -->|No / Timeout / Rate Limit| RuleFallback[Activate Heuristic Rule-Based Template Generator]
    RuleFallback --> FallbackPlan[Construct Structured Algorithmic Recovery Plan]
    FallbackPlan --> DeliverPlan
```

This guarantees zero application downtime or broken UI components during network drops, API quota exhaustion, or offline study sessions.

