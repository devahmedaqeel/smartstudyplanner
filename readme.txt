================================================================================
 SMART STUDY PLANNER WITH AI RECOMMENDATIONS
 Enhanced with the AI Study Risk & Readiness Radar (FYP 2026)
================================================================================

1. PROJECT OVERVIEW
-------------------
Smart Study Planner is an undergraduate Final Year Project (FYP) engineered to
proactively detect academic risk before it is too late. Unlike passive to-do lists
or calendars, it calculates multi-factor exam readiness, provides evidence-based
explainability, and synthesizes an actionable, 1-click adoptable recovery roadmap.
The system is 100% offline-safe with zero external CDN or cloud API dependencies.


2. STEP-BY-STEP NEW SYSTEM SETUP
--------------------------------
QUICK START (Windows): just double-click start.bat
   It creates the virtual environment, installs packages, and opens
   http://127.0.0.1:5000 in your browser automatically.

Manual steps (Windows/Mac/Linux):

STEP 1: Open Terminal / Command Prompt / PowerShell in the project root folder:
   cd path/to/SmartStudyPlanner

STEP 2: Create a Python Virtual Environment:
   python -m venv .venv

STEP 3: Activate the Virtual Environment:
   * Windows (PowerShell):
     .\.venv\Scripts\Activate.ps1
   * Windows (CMD):
     .venv\Scripts\activate.bat
   * macOS / Linux:
     source .venv/bin/activate

STEP 4: Install Dependencies:
   pip install -r requirements.txt

STEP 5: Initialize Database & Run Migrations:
   * Option A (Recommended for Presentation / Demo):
     python migrate.py fresh
     python migrate.py demo
     (This creates tables, seeds admin, and creates the showcase demo student with live data!)

   * Option B (Basic Empty Database with Admin Only):
     python migrate.py fresh

STEP 6: Start the Local Development Server:
   python run.py

   The application will be live at:
   http://127.0.0.1:5000

AI API KEY SETUP (Google Gemini or OpenAI):
   Open the .env file and set GEMINI_API_KEY=your-key (or OPENAI_API_KEY),
   or enter it via Admin Portal -> Settings. Then restart python run.py.
   If Gemini is busy, the system retries and switches to a backup model.
   If no key is set (or no internet), it operates in offline mode with
   built-in deterministic heuristics - every feature still works.



3. DEFAULT PORTALS & LOGIN CREDENTIALS
--------------------------------------
================================================================================
A. FYP DEMONSTRATION STUDENT 1 (PRIMARY SHOWCASE ACCOUNT)
================================================================================
   * Full Name:   Shahzaib Jameel
   * Portal URL:  http://127.0.0.1:5000/app/login
   * Username:    shahzaib  (alias: demo_student)
   * Email:       shahzaib@planner.local
   * Password:    Password123!

   Pre-Loaded Presentation Showcase:
   - Course 1: CS301 (Data Structures)     -> HIGH RISK   (Final Exam in 3 days, 4 hard topics pending, live Recovery Plan)
   - Course 2: CS304 (Database Systems)    -> MEDIUM RISK (Midterm in 10 days, 70.5% readiness)
   - Course 3: SE301 (Software Engg)       -> LOW RISK    (Midterm in 18 days, 86.0% readiness)
   - Course 4: CS308 (Computer Networks)   -> ACTIVE      (Ongoing course with structured topics)
   - Today's Agenda: Pre-scheduled study block with 1-click "Log Reflection"
   - In-App Alerts:  3 active proactive warnings in top navbar bell dropdown

================================================================================
B. FYP DEMONSTRATION STUDENT 2 (PARTNER ACCOUNT)
================================================================================
   * Full Name:   Ahsan Faryad
   * Portal URL:  http://127.0.0.1:5000/app/login
   * Username:    ahsan  (alias: ahsan_faryad / student)
   * Email:       ahsan@planner.local
   * Password:    Password123!

================================================================================
C. ADMINISTRATOR ACCOUNT (MANAGEMENT PORTAL)
================================================================================
   * Full Name:   System Administrator
   * Portal URL:  http://127.0.0.1:5000/admin/login
   * Username:    admin
   * Email:       admin@smartstudy.com
   * Password:    admin123

   Admin Features:
   - Student directory with live active / suspended status toggles
   - System settings (platform title, contact email, address)
   - User account status management (1 = Active, 0 = Suspended)


4. DATABASE MIGRATION CLI COMMANDS
----------------------------------
The project includes a friendly Laravel-style migration runner (`migrate.py`):

   * python migrate.py            -> Run pending migrations (up)
   * python migrate.py rollback   -> Drop all tables (down)
   * python migrate.py fresh      -> Drop all tables + recreate fresh + seed admin
   * python migrate.py demo       -> Seed FYP showcase student (demo_student)
   * python migrate.py seed       -> Seed default admin user & settings
   * python migrate.py status     -> View all database tables & live row counts

Before any supervisor demo, you can reset to a pristine showcase state anytime:
   python migrate.py demo
   (or: python database/seeds/fyp_demo_seeder.py)
