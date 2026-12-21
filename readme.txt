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
All pages work offline with zero external CDNs; live Gemini AI is used when the
internet is available, with an automatic offline fallback.


2. INSTALLATION GUIDE (VISUAL STUDIO CODE)
------------------------------------------
REQUIREMENTS
   * Windows 10/11 (macOS/Linux also work)
   * Python 3.10 or newer: https://www.python.org/downloads/
     IMPORTANT (Windows): tick "Add python.exe to PATH" during installation.
   * Visual Studio Code: https://code.visualstudio.com/
   * Internet connection (for installing packages and for live Gemini AI)

STEP 1 - Extract the ZIP
   Right-click SmartStudyPlanner_Client.zip -> "Extract All...".

STEP 2 - Open the folder in VS Code
   VS Code -> File -> Open Folder... -> select the extracted "SmartStudyPlanner" folder.

STEP 3 - Open the terminal
   VS Code menu: Terminal -> New Terminal.

STEP 4 - First time only: create the environment and install packages
   Windows (PowerShell terminal):
      python -m venv .venv
      .\.venv\Scripts\Activate.ps1
      pip install -r requirements.txt

   macOS / Linux:
      python3 -m venv .venv
      source .venv/bin/activate
      pip install -r requirements.txt

   If PowerShell says "running scripts is disabled", run this once, then activate again:
      Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

STEP 5 - Run the app
      python run.py

   The terminal shows "AI mode: Live AI via Gemini key (.env)".
   Open http://127.0.0.1:5000 in your browser.

STEP 6 - Stop the app
   Click in the terminal and press CTRL+C.

NEXT TIME: open the folder in VS Code, open a terminal, then run:
      .\.venv\Scripts\Activate.ps1      (macOS/Linux: source .venv/bin/activate)
      python run.py

LIVE GEMINI AI
   The Gemini API key is already configured in the .env file in the project folder,
   so no key needs to be entered. AI features: StudyBuddy AI Advisor, Dashboard
   recommendations, and Risk Radar recovery plans.
   If the main Gemini model is busy, the app retries and switches to backup models
   automatically. Without internet (or if Gemini is down) every feature still works
   using the built-in offline engine (badges show "Rule-Based" / "Offline").
   Keep the .env file private: it contains the API key.

TROUBLESHOOTING
   * "python is not recognized"   -> reinstall Python with "Add python.exe to PATH"
                                     ticked, then restart VS Code.
   * "No module named flask"      -> activate the environment (STEP 4), then
                                     pip install -r requirements.txt
   * "Port 5000 is already in use"-> the app is already running in another terminal.
   * AI shows "Offline" / "Rule-Based" -> check the internet connection, and that
                                     .env contains GEMINI_API_KEY=...
   * Reset the demo data          -> python migrate.py demo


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
