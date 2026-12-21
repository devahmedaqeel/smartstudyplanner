# **SOFTWARE REQUIREMENTS SPECIFICATION** 

## **Smart Study Planner with AI Recommendations** 

**Enhanced with AI Study Risk & Readiness Radar** 

|**Submitted By**|**Shahzaib Jameel (Roll No. 06)**<br>**Ahsan Faryad (Roll No. 10)**|
|---|---|
|Department|Department of Software Engineering|
|University|University of Kotli Azad Jammu and Kashmir|
|Supervisor|Mr. Saim Qureshi|
|Project Type|Final Year Project|
|Proposal Date|16-Feb-2026|
|Expected Completion|December-2026|



Smart Study Planner with AI Recommendations — SRS 

### **TABLE OF CONTENTS** 

Right-click this table and select “Update Field” to generate page numbers. 

#### **1. Introduction** 

##### **1.1 Purpose** 

This Software Requirements Specification (SRS) defines the requirements for Smart Study Planner with AI Recommendations. It is a web-based application that helps students organize academic tasks, manage deadlines, receive personalized study recommendations, monitor progress, and identify preparation risks before examinations. 

##### **1.2 Scope** 

The system will provide authentication, subject and task management, a smart calendar, AI recommendations, progress analytics, and a new AI Study Risk & Readiness Radar. The new module estimates preparation readiness, identifies risk factors, explains why a subject is at risk, and generates a recovery plan. 

##### **1.3 Product Perspective** 

The system follows a Three-Tier Architecture: Presentation Layer, Logic Layer, and Data Layer. The frontend may use React.js or HTML/CSS/JavaScript, the backend may use Python with Flask/FastAPI, and a database such as PostgreSQL or MongoDB will store application data. 

##### **1.4 Intended Users** 

- School, college, and university students. 

- University students managing semester-long academic work. 

- Final-year students managing research, coding, documentation, and milestones. 

##### **1.5 Definitions** 

|**Term**|**Meaning**|
|---|---|
|AI Recommendation|System-generated suggestion for study priority or session<br>planning.|
|Readiness Score|Estimated percentage representing preparation status for a<br>subject/exam.|
|Risk Level|Low, Medium, or High indication of possible preparation<br>difficulty.|
|Risk Factor|Evidence-based reason contributing to preparation risk.|
|Recovery Plan|Revised study actions intended to reduce identified risk.|



#### **2. Overall Description** 

##### **2.1 Product Functions** 

- User registration, login, and profile management. 

- Subject and task creation with deadlines, difficulty and estimated duration. 

- Automatic task prioritization. 

- Daily and weekly study scheduling. 

Smart Study Planner with AI Recommendations — SRS 

- AI-generated study recommendations. 

- Progress tracking through completion percentages and visual analytics. 

- AI Study Risk & Readiness Radar. 

- Risk explanation and recovery-plan generation. 

- Optional Google Calendar synchronization. 

##### **2.2 User Characteristics** 

Users are expected to have basic computer or smartphone knowledge. No advanced technical knowledge is required. 

##### **2.3 Operating Environment** 

- Desktop and mobile web browsers. 

- Internet connection for hosted services and optional external APIs. 

- Web server/backend supporting the finalized project stack. 

##### **2.4 Constraints** 

- Recommendation quality depends on accurate user data. 

- External AI/calendar APIs may have availability or quota limitations. 

- The final technology stack must be fixed before implementation. 

- The system is for academic planning and does not diagnose medical or psychological conditions. 

#### **3. Functional Requirements** 

|**ID**|**Requirement**|**Description**|
|---|---|---|
|FR-01|Authentication|Register, log in, log out and maintain<br>profile.|
|FR-02|Subjects|Add, edit, view and remove subjects.|
|FR-03|Tasks|Create tasks with title, subject,<br>deadline, difficulty, duration and<br>status.|
|FR-04|Prioritization|Classify tasks as High, Medium or Low<br>priority.|
|FR-05|Calendar|Display daily and weekly study<br>sessions.|
|FR-06|AI Recommendations|Generate personalized study<br>recommendations.|
|FR-07|Progress|Show completed, pending and<br>overdue work.|
|FR-08|Exam Setup|Create exams and associate<br>topics/tasks.|
|FR-09|Readiness Score|Estimate preparation percentage using<br>available study/performance data.|
|FR-10|Risk Detection|Identify Low, Medium or High<br>preparation risk.|
|FR-11|Risk Explanation|Display the main factors contributing<br>to risk.|
|FR-12|Recovery Plan|Generate revised actions to reduce<br>identified risk.|
|FR-13|Missed Sessions|Record missed sessions and account<br>for them in analysis.|
|FR-14|Performance|Record quiz/mock-test results where<br>applicable.|
|FR-15|Calendar API|Optionally synchronize deadlines with<br>Google Calendar.|
|FR-16|Notifications|Optionally notify users of deadlines,<br>high risk or missed sessions.|



Smart Study Planner with AI Recommendations — SRS 

#### **4. New Feature — AI Study Risk & Readiness Radar** 

##### **4.1 Objective** 

The Risk & Readiness Radar extends the original planner. Instead of only answering what the student should study next, it evaluates how prepared the student is, identifies why the student is at risk, and recommends how to recover. 

##### **4.2 Inputs** 

- Exam date and remaining days 

- Topic/task completion 

- Task difficulty 

- Estimated and actual study time 

- Recent quiz/mock-test results, when available 

- Missed study sessions 

- Current workload and pending tasks 

##### **4.3 Outputs** 

- Readiness Score, e.g. 68%. 

- Risk Level: Low / Medium / High. 

- Risk factors with simple explanations. 

- Recommended recovery actions. 

- Updated study sessions and priorities. 

##### **4.4 Risk-to-Recovery Flow** 

Student Data → Readiness Analysis → Risk Detection → Risk Explanation → Recovery Plan → Updated Schedule → Progress Reassessment 

##### **4.5 Example** 

If an exam is six days away, only 40% of planned topics are complete, two study sessions were missed, and recent quiz performance is weak, the system may mark the subject High Risk. It explains the contributing factors and proposes focused revision sessions plus a practice test. 

##### **4.6 Explainability** 

The system should not show a risk score without an understandable reason when sufficient data is available. The dashboard should show the main factors contributing to the assessment. 

#### **5. Non-Functional Requirements** 

|**ID**|**Category**|**Requirement**|
|---|---|---|
|NFR-01|Usability|Simple interface requiring no technical<br>training.|
|NFR-02|Performance|Normal operations should respond<br>within an acceptable time for expected<br>project load.|
|NFR-03|Security|Protect authentication data and<br>academic records from unauthorized<br>access.|
|NFR-04|Privacy|Collect only information necessary for<br>study planning.|
|NFR-05|Reliability|Core planner functions remain usable<br>if an optional external API is<br>unavailable.|



Smart Study Planner with AI Recommendations — SRS 

|NFR-06|Availability|Accessible through supported<br>browsers when online.|
|---|---|---|
|NFR-07|Maintainability|Modular design so recommendation<br>and risk logic can be improved<br>independently.|
|NFR-08|Scalability|Support increasing users, subjects<br>and tasks without major redesign.|
|NFR-09|Explainability|Risk and recommendation results<br>should provide understandable<br>reasons where applicable.|
|NFR-10|Compatibility|Support common modern web<br>browsers.|



#### **6. System Architecture and Data Requirements** 

##### **6.1 Three-Tier Architecture** 

|**Layer**|**Responsibility**|**Possible Technology**|
|---|---|---|
|Presentation|Dashboard, forms, calendar, analytics<br>and risk UI|React.js / HTML, CSS, JavaScript /<br>Bootstrap 5|
|Logic|Authentication, task processing,<br>recommendations and risk analysis|Python Flask/FastAPI|
|Data|Users, subjects, tasks, exams,<br>progress and assessments|MySql|



##### **6.2 Core Data Entities** 

- User 

- Subject 

- Task 

- Exam 

- Study Session 

- Progress Record 

- 

- Risk Assessment 

- Recovery Plan 

##### **6.3 Risk Assessment Data** 

|**Field**|**Purpose**|
|---|---|
|exam_id|Identifies the related exam.|
|readiness_score|Stores estimated preparation percentage.|
|risk_level|Stores Low, Medium or High.|
|risk_factors|Stores the main reasons for risk.|
|assessment_date|Records when assessment was generated.|
|recommended_actions|Stores recovery actions.|



#### **7. User Interface Requirements** 

##### **7.1 Main Screens** 

1. Login / Registration 

2. Student Dashboard 

3. Subjects and Tasks 

4. Smart Calendar 

5. AI Recommendations 

6. Progress Analytics 

Smart Study Planner with AI Recommendations — SRS 

7. Exam Preparation 

8. AI Risk & Readiness Radar 

9. Recovery Plan 

##### **7.2 Risk Radar Screen** 

Each subject/exam should show a readiness percentage, risk level, top risk factors, and recommended next action. The interface should remain simple and responsive on mobile screens. 

#### **8. External Interfaces and APIs** 

##### **8.1 Google Calendar API** 

The system may synchronize selected deadlines or scheduled events with Google Calendar. 

##### **8.2 AI Service / Custom ML Model** 

The recommendation component may use an OpenAI API or a custom Flask-based machine learning model, as stated in the project proposal. The final implementation must document which approach is selected. 

##### **8.3 API Failure Handling** 

If an external AI service is unavailable, core planning should remain usable. A predefined recommendation/risk fallback can be implemented for essential functions. 

#### **9. Testing Requirements** 

- Unit testing for task, priority, readiness and risk calculations. 

- API testing using Postman. 

- Integration testing between frontend, backend, database and AI service. 

- System testing of complete student workflows. 

- Usability testing with representative students. 

- Testing Low, Medium and High risk scenarios, incomplete data and missed sessions. 

- Security testing for authentication and unauthorized access. 

##### **9.1 Sample Risk Test Cases** 

|**Test**|**Condition**|**Expected Result**|
|---|---|---|
|TC-R01|High workload + near exam + low<br>completion|High risk and contributing factors<br>shown.|
|TC-R02|Low workload + high completion +<br>sufficient days|Low risk / high readiness.|
|TC-R03|Two missed sessions|Missed sessions affect risk analysis.|
|TC-R04|New exam with insufficient data|System avoids unsupported certainty<br>and requests/uses available data.|
|TC-R05|AI API unavailable|Core planner remains usable; fallback<br>is used if implemented.|



#### **10. Security and Privacy Requirements** 

- Passwords shall use secure hashing and never be stored in plain text. 

- Authenticated users shall access only their own academic records. 

- API keys and secrets shall not be hard-coded in frontend code or public repositories. 

- Secrets should be stored through environment variables or equivalent secure configuration. 

Smart Study Planner with AI Recommendations — SRS 

- Only necessary academic-planning data should be collected. 

#### **11. Acceptance Criteria** 

- A student can create an account and access a personal dashboard. 

- Subjects, tasks and exams can be created and managed. 

- The system generates priorities and study sessions. 

- The calendar displays the plan. 

- Progress analytics reflect task completion. 

- The Risk & Readiness Radar produces an estimate when sufficient data exists. 

- The system explains major risk factors. 

- A recovery plan is generated for identified risk. 

- Core planner functions remain available when optional external services fail, according to the implemented fallback design. 

- The final application works on supported desktop and mobile browsers. 

#### **12. Development Methodology and Tools** 

##### **12.1 Methodology** 

The project will follow Agile Methodology with iterative development and testing. The recommendation engine and Risk Radar can be refined through testing and student feedback. 

##### **12.2 Tools and Technologies** 

|**Area**|**Tools**|
|---|---|
|Frontend|React.js or HTML/CSS/JavaScript|
|Backend|Python with Flask/FastAPI|
|Database|PostgreSQL|
|AI|OpenAI API|



#### **13. Future Enhancements** 

- Personalized learning-resource recommendations. 

- Optional teacher/supervisor dashboard. 

- More advanced models trained on anonymized study-history data. 

- Offline support for selected planner functions. 

- Gamification and achievement mechanisms. 

- Integration with additional educational platforms. 

#### **14. Summary** 

Smart Study Planner with AI Recommendations is a web-based academic planning system. The main enhancement in this revised SRS is the AI Study Risk & Readiness Radar. It estimates preparation readiness, identifies risk factors, explains the causes, and provides a recovery plan. The feature strengthens the AI contribution while remaining a software-only solution without physical sensors. 

#### **15. Source Basis** 

This SRS is based on the submitted project proposal titled “Smart Study Planner with AI Recommendations,” including its stated problem, goals, architecture, modules, benefits, technologies, APIs 

Smart Study Planner with AI Recommendations — SRS 

and methodology. The AI Study Risk & Readiness Radar and its associated requirements are newly proposed additions for the revised project. 

Smart Study Planner with AI Recommendations — SRS 

