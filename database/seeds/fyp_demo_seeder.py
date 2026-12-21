"""
Comprehensive FYP Presentation Demo Seeder
------------------------------------------
Constructs the definitive showcase student for undergraduate degree viva,
supervisor demonstrations, and examiner evaluation.

Showcases all 3 AI risk tiers simultaneously:
1. CS301 (Data Structures & Algorithms)   -> HIGH RISK   (Final Exam in 3 days, 4 hard pending topics, missed sessions, live Recovery Plan)
2. CS304 (Database Systems)               -> MEDIUM RISK (Midterm in 10 days, moderate syllabus backlog)
3. SE301 (Software Engineering)           -> LOW RISK    (Midterm in 18 days, strong adherence & high confidence)
4. CS308 (Computer Networks)              -> ACTIVE      (Ongoing course with structured topics)

Single-Command Reset:
    python database/seeds/fyp_demo_seeder.py
"""

import os
import sys
from datetime import datetime, timedelta

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from run import create_app
from core import db, query, query_one, execute
from app.models.user import User
from app.models.subject import Subject
from app.models.task import Task
from app.models.exam import Exam
from app.models.study_session import StudySession
from app.models.notification import Notification
from app.services.app.radar_service import RadarService


DEMO_STUDENT = {
    "username": "shahzaib",
    "email": "shahzaib@planner.local",
    "password": "Password123!",
    "full_name": "Shahzaib Jameel",
    "preferred_daily_hours": 3.5,
    "preferred_timeslot": "Evening (18:00 - 22:00)",
    "session_duration_minutes": 45,
    "pace_factor": 1.0,
    "max_daily_capacity_hours": 6.0
}

SECOND_STUDENT = {
    "username": "ahsan",
    "email": "ahsan@planner.local",
    "password": "Password123!",
    "full_name": "Ahsan Faryad",
    "preferred_daily_hours": 3.0,
    "preferred_timeslot": "Morning (08:00 - 12:00)",
    "session_duration_minutes": 45,
    "pace_factor": 1.0,
    "max_daily_capacity_hours": 6.0
}


def reset_demo_student(user_id):
    """Purge any previous demonstration data for clean idempotent seeding."""
    print(f"[*] Resetting previous academic records for Student #{user_id}...")
    execute("DELETE FROM recovery_plans WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM risk_assessments WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM study_sessions WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM notifications WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM tasks WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM exams WHERE user_id = :uid", {"uid": user_id})
    execute("DELETE FROM subjects WHERE user_id = :uid", {"uid": user_id})


def run_fyp_demo_seeder():
    """Main execution routine for FYP presentation seeder."""
    print("\n=======================================================")
    print("[SEED] SMART STUDY PLANNER - FYP PRESENTATION DEMO SEEDER")
    print("=======================================================\n")

    app = create_app()
    with app.app_context():
        now = datetime.now()

        # 1. Setup Showcase Student: Shahzaib Jameel
        student = User.find_by_username("shahzaib") or User.find_by_username("demo_student")
        if not student:
            User.create(
                username=DEMO_STUDENT["username"],
                email=DEMO_STUDENT["email"],
                password=DEMO_STUDENT["password"],
                full_name=DEMO_STUDENT["full_name"],
                role="student",
                preferred_daily_hours=DEMO_STUDENT["preferred_daily_hours"],
                preferred_timeslot=DEMO_STUDENT["preferred_timeslot"],
                session_duration_minutes=DEMO_STUDENT["session_duration_minutes"],
                pace_factor=DEMO_STUDENT["pace_factor"],
                max_daily_capacity_hours=DEMO_STUDENT["max_daily_capacity_hours"]
            )
            student = User.find_by_username("shahzaib")
            print(f"[+] Created Demo Student Account: {student['full_name']} (Username: {student['username']}, ID: {student['id']})")
        else:
            execute("""
                UPDATE users
                SET username = :un, email = :em, full_name = :fn, preferred_daily_hours = :pdh, preferred_timeslot = :pts,
                    session_duration_minutes = :sdm, max_daily_capacity_hours = :mdc, status = 1
                WHERE id = :id
            """, {
                "un": DEMO_STUDENT["username"],
                "em": DEMO_STUDENT["email"],
                "fn": DEMO_STUDENT["full_name"],
                "pdh": DEMO_STUDENT["preferred_daily_hours"],
                "pts": DEMO_STUDENT["preferred_timeslot"],
                "sdm": DEMO_STUDENT["session_duration_minutes"],
                "mdc": DEMO_STUDENT["max_daily_capacity_hours"],
                "id": student["id"]
            })
            print(f"[i] Updated Demo Student Account: {DEMO_STUDENT['full_name']} (Username: {DEMO_STUDENT['username']}, ID: {student['id']})")

        # 2. Setup Partner Student: Ahsan Faryad
        ahsan = User.find_by_username("ahsan") or User.find_by_email("ahsan@planner.local")
        if not ahsan:
            User.create(
                username=SECOND_STUDENT["username"],
                email=SECOND_STUDENT["email"],
                password=SECOND_STUDENT["password"],
                full_name=SECOND_STUDENT["full_name"],
                role="student",
                preferred_daily_hours=SECOND_STUDENT["preferred_daily_hours"],
                preferred_timeslot=SECOND_STUDENT["preferred_timeslot"],
                session_duration_minutes=SECOND_STUDENT["session_duration_minutes"],
                pace_factor=SECOND_STUDENT["pace_factor"],
                max_daily_capacity_hours=SECOND_STUDENT["max_daily_capacity_hours"]
            )
            ahsan = User.find_by_username("ahsan")
            print(f"[+] Created Partner Student Account: {ahsan['full_name']} (Username: {ahsan['username']}, ID: {ahsan['id']})")
        else:
            execute("""
                UPDATE users
                SET username = :un, email = :em, full_name = :fn, preferred_daily_hours = :pdh, preferred_timeslot = :pts,
                    session_duration_minutes = :sdm, max_daily_capacity_hours = :mdc, status = 1
                WHERE id = :id
            """, {
                "un": SECOND_STUDENT["username"],
                "em": SECOND_STUDENT["email"],
                "fn": SECOND_STUDENT["full_name"],
                "pdh": SECOND_STUDENT["preferred_daily_hours"],
                "pts": SECOND_STUDENT["preferred_timeslot"],
                "sdm": SECOND_STUDENT["session_duration_minutes"],
                "mdc": SECOND_STUDENT["max_daily_capacity_hours"],
                "id": ahsan["id"]
            })
            print(f"[i] Updated Partner Student Account: {SECOND_STUDENT['full_name']} (Username: {SECOND_STUDENT['username']}, ID: {ahsan['id']})")

        student_id = student["id"]
        reset_demo_student(student_id)

        # -----------------------------------------------------------------
        # COURSE 1: Data Structures & Algorithms (CS301) — HIGH RISK DEMO
        # -----------------------------------------------------------------
        print("\n[1/4] Seeding Course: Data Structures & Algorithms (CS301) [HIGH RISK SHOWCASE]...")
        Subject.create(
            user_id=student_id,
            name="Data Structures & Algorithms",
            code="CS301",
            color_accent="#2563eb",
            credit_hours=4,
            difficulty_baseline=4,
            weekly_target_hours=6.0,
            target_grade="A"
        )
        cs301 = query_one("SELECT id FROM subjects WHERE user_id = :uid AND code = 'CS301'", {"uid": student_id})
        cs301_id = cs301["id"]

        # Topics for CS301
        cs301_topics = [
            ("Asymptotic Analysis & Big-O Bounds", "Master Theorem, recurrence relations, best/worst bounds", -4, 45, "EASY", "LOW", "INTERMEDIATE", 4, "COMPLETED"),
            ("Balanced AVL Trees & Rotations", "Single and double rebalancing rotations on binary search trees", 2, 90, "HARD", "HIGH", "BASIC", 2, "IN_PROGRESS"),
            ("Graph Traversals (BFS, DFS & Topological)", "Topological sorting, cycle detection in DAGs", 3, 75, "HARD", "HIGH", "BASIC", 2, "PENDING"),
            ("Dynamic Programming & Knapsack", "0/1 Knapsack problem, optimal substructure, overlapping subproblems", 3, 120, "HARD", "HIGH", "NONE", 1, "PENDING"),
            ("Shortest Path & Dijkstra Algorithm", "Priority queues, edge relaxations, Dijkstra and Bellman-Ford proofs", 4, 90, "HARD", "HIGH", "NONE", 1, "PENDING"),
        ]

        task_ids_cs301 = []
        for title, desc, days_ahead, dur, diff, prio, prior, conf, tstatus in cs301_topics:
            deadline_dt = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d 23:59:59")
            Task.create(student_id, cs301_id, title, desc, deadline_dt, dur, diff, prio, prior, conf)
            t_row = query_one("SELECT id FROM tasks WHERE user_id = :uid AND title = :tt", {"uid": student_id, "tt": title})
            if tstatus != "PENDING":
                Task.update_status(t_row["id"], student_id, tstatus)
            task_ids_cs301.append(t_row["id"])

        # High Risk Exam: In 3 Days!
        exam_cs301_date = (now + timedelta(days=3)).strftime("%Y-%m-%d 09:00:00")
        Exam.create(
            user_id=student_id,
            subject_id=cs301_id,
            title="DSA Comprehensive Final Exam",
            exam_type="FINAL",
            exam_date=exam_cs301_date,
            target_score_percentage=85.0,
            weightage_in_course=45.0
        )
        exam_cs301 = query_one("SELECT id FROM exams WHERE user_id = :uid AND subject_id = :sid", {"uid": student_id, "sid": cs301_id})
        exam_cs301_id = exam_cs301["id"]

        # Link all topics to this exam
        for tid in task_ids_cs301:
            execute("UPDATE tasks SET exam_id = :eid WHERE id = :tid", {"eid": exam_cs301_id, "tid": tid})

        # Study Sessions for CS301 (2 completed, 1 missed, 1 today)
        past_2d = (now - timedelta(days=2, hours=2)).strftime("%Y-%m-%d %H:%M:%S")
        StudySession.quick_log(student_id, cs301_id, "Big-O Notation Deep Dive", 45, focus_rating=5, distraction_level="NONE", energy_level="HIGH", session_time=past_2d)

        past_1d_missed = (now - timedelta(days=1, hours=3)).strftime("%Y-%m-%d 19:00:00")
        past_1d_missed_end = (now - timedelta(days=1, hours=2, minutes=15)).strftime("%Y-%m-%d 19:45:00")
        execute("""
            INSERT INTO study_sessions (user_id, subject_id, task_id, title, start_time, end_time, duration_minutes, actual_duration_minutes, session_status, focus_rating, distraction_level, energy_level, notes, status)
            VALUES (:uid, :sid, :tid, 'Missed AVL Trees Practice', :st, :et, 45, 0, 'MISSED', 1, 'HIGH', 'LOW', 'Cancelled due to university project deadline.', 1)
        """, {"uid": student_id, "sid": cs301_id, "tid": task_ids_cs301[1], "st": past_1d_missed, "et": past_1d_missed_end})

        today_sched_time = (now + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
        today_sched_end = (now + timedelta(hours=2, minutes=60)).strftime("%Y-%m-%d %H:%M:%S")
        StudySession.schedule(student_id, cs301_id, "Graph Traversals & BFS Implementation", today_sched_time, today_sched_end, 60, task_ids_cs301[2], "Focus on cycle detection proof.")

        # Pre-evaluate Exam & Synthesize Recovery Plan
        dsa_assessment = RadarService.evaluate_exam(student_id, exam_cs301_id, save_to_db=True)
        dsa_plan = RadarService.generate_recovery_plan(student_id, exam_cs301_id, save_to_db=True)
        print(f"  -> Evaluated CS301: Risk Level = {dsa_assessment['risk_level']} ({dsa_assessment['readiness_score']}%)")
        print(f"  -> Generated Recovery Plan ID #{dsa_plan['id']} ({len(dsa_plan['recovery_actions'])} prioritized steps)")

        # -----------------------------------------------------------------
        # COURSE 2: Database Systems (CS304) — MEDIUM RISK DEMO
        # -----------------------------------------------------------------
        print("\n[2/4] Seeding Course: Database Systems (CS304) [MEDIUM RISK SHOWCASE]...")
        Subject.create(
            user_id=student_id,
            name="Database Systems",
            code="CS304",
            color_accent="#059669",
            credit_hours=3,
            difficulty_baseline=3,
            weekly_target_hours=4.5,
            target_grade="A"
        )
        cs304 = query_one("SELECT id FROM subjects WHERE user_id = :uid AND code = 'CS304'", {"uid": student_id})
        cs304_id = cs304["id"]

        cs304_topics = [
            ("Relational Data Model & E-R Diagrams", "Entity sets, relationship mapping, cardinality constraints", -3, 60, "EASY", "LOW", "INTERMEDIATE", 5, "COMPLETED"),
            ("SQL Queries, Aggregations & Joins", "GROUP BY, HAVING, subqueries, inner/outer joins", -1, 60, "MEDIUM", "MEDIUM", "BASIC", 4, "COMPLETED"),
            ("Schema Normalization (1NF to BCNF)", "Functional dependencies, lossless joins, dependency preservation", 8, 75, "MEDIUM", "HIGH", "BASIC", 3, "IN_PROGRESS"),
            ("Transaction ACID & Concurrency Control", "Serializability, two-phase locking (2PL), deadlocks", 9, 90, "HARD", "HIGH", "BASIC", 2, "PENDING"),
        ]

        task_ids_cs304 = []
        for title, desc, days_ahead, dur, diff, prio, prior, conf, tstatus in cs304_topics:
            deadline_dt = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d 23:59:59")
            Task.create(student_id, cs304_id, title, desc, deadline_dt, dur, diff, prio, prior, conf)
            t_row = query_one("SELECT id FROM tasks WHERE user_id = :uid AND title = :tt", {"uid": student_id, "tt": title})
            if tstatus != "PENDING":
                Task.update_status(t_row["id"], student_id, tstatus)
            task_ids_cs304.append(t_row["id"])

        exam_cs304_date = (now + timedelta(days=10)).strftime("%Y-%m-%d 14:00:00")
        Exam.create(
            user_id=student_id,
            subject_id=cs304_id,
            title="DBMS Midterm Assessment",
            exam_type="MIDTERM",
            exam_date=exam_cs304_date,
            target_score_percentage=80.0,
            weightage_in_course=30.0
        )
        exam_cs304 = query_one("SELECT id FROM exams WHERE user_id = :uid AND subject_id = :sid", {"uid": student_id, "sid": cs304_id})
        exam_cs304_id = exam_cs304["id"]

        for tid in task_ids_cs304:
            execute("UPDATE tasks SET exam_id = :eid WHERE id = :tid", {"eid": exam_cs304_id, "tid": tid})

        StudySession.quick_log(student_id, cs304_id, "SQL Complex Query Practice", 60, focus_rating=4, distraction_level="LOW", energy_level="MEDIUM", session_time=(now - timedelta(days=3)).strftime("%Y-%m-%d 17:00:00"))

        dbms_assessment = RadarService.evaluate_exam(student_id, exam_cs304_id, save_to_db=True)
        print(f"  -> Evaluated CS304: Risk Level = {dbms_assessment['risk_level']} ({dbms_assessment['readiness_score']}%)")

        # -----------------------------------------------------------------
        # COURSE 3: Software Engineering Principles (SE301) — LOW RISK DEMO
        # -----------------------------------------------------------------
        print("\n[3/4] Seeding Course: Software Engineering Principles (SE301) [LOW RISK SHOWCASE]...")
        Subject.create(
            user_id=student_id,
            name="Software Engineering Principles",
            code="SE301",
            color_accent="#7c3aed",
            credit_hours=3,
            difficulty_baseline=2,
            weekly_target_hours=4.0,
            target_grade="A"
        )
        se301 = query_one("SELECT id FROM subjects WHERE user_id = :uid AND code = 'SE301'", {"uid": student_id})
        se301_id = se301["id"]

        se301_topics = [
            ("Agile Scrum Methodology & Sprints", "Sprint ceremonies, backlog grooming, burndown charts", -5, 45, "EASY", "LOW", "INTERMEDIATE", 5, "COMPLETED"),
            ("Software Architecture & Microservices", "Layered architectures, loose coupling, API gateways", -2, 60, "MEDIUM", "MEDIUM", "INTERMEDIATE", 5, "COMPLETED"),
            ("Design Patterns (Creational & Structural)", "Factory, Singleton, Adapter, Decorator implementation", 15, 60, "MEDIUM", "MEDIUM", "INTERMEDIATE", 4, "COMPLETED"),
            ("DevOps, Testing & CI/CD Pipelines", "Unit tests, integration pipelines, automated GitHub actions", 16, 45, "MEDIUM", "LOW", "BASIC", 4, "IN_PROGRESS"),
        ]

        task_ids_se301 = []
        for title, desc, days_ahead, dur, diff, prio, prior, conf, tstatus in se301_topics:
            deadline_dt = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d 23:59:59")
            Task.create(student_id, se301_id, title, desc, deadline_dt, dur, diff, prio, prior, conf)
            t_row = query_one("SELECT id FROM tasks WHERE user_id = :uid AND title = :tt", {"uid": student_id, "tt": title})
            if tstatus != "PENDING":
                Task.update_status(t_row["id"], student_id, tstatus)
            task_ids_se301.append(t_row["id"])

        exam_se301_date = (now + timedelta(days=18)).strftime("%Y-%m-%d 11:00:00")
        Exam.create(
            user_id=student_id,
            subject_id=se301_id,
            title="Software Engineering Midterm",
            exam_type="MIDTERM",
            exam_date=exam_se301_date,
            target_score_percentage=90.0,
            weightage_in_course=30.0
        )
        exam_se301 = query_one("SELECT id FROM exams WHERE user_id = :uid AND subject_id = :sid", {"uid": student_id, "sid": se301_id})
        exam_se301_id = exam_se301["id"]

        for tid in task_ids_se301:
            execute("UPDATE tasks SET exam_id = :eid WHERE id = :tid", {"eid": exam_se301_id, "tid": tid})

        StudySession.quick_log(student_id, se301_id, "Scrum & Sprint Planning Review", 45, focus_rating=5, distraction_level="NONE", energy_level="HIGH", session_time=(now - timedelta(days=4)).strftime("%Y-%m-%d 15:00:00"))
        StudySession.quick_log(student_id, se301_id, "Design Patterns in Python", 60, focus_rating=5, distraction_level="NONE", energy_level="HIGH", session_time=(now - timedelta(days=2)).strftime("%Y-%m-%d 16:00:00"))

        se_assessment = RadarService.evaluate_exam(student_id, exam_se301_id, save_to_db=True)
        print(f"  -> Evaluated SE301: Risk Level = {se_assessment['risk_level']} ({se_assessment['readiness_score']}%)")

        # -----------------------------------------------------------------
        # COURSE 4: Computer Networks (CS308) — SCHEDULED ACTIVE COURSE
        # -----------------------------------------------------------------
        print("\n[4/4] Seeding Course: Computer Networks (CS308) [ACTIVE COURSE]...")
        Subject.create(
            user_id=student_id,
            name="Computer Networks",
            code="CS308",
            color_accent="#d97706",
            credit_hours=3,
            difficulty_baseline=3,
            weekly_target_hours=4.0,
            target_grade="B"
        )
        cs308 = query_one("SELECT id FROM subjects WHERE user_id = :uid AND code = 'CS308'", {"uid": student_id})
        cs308_id = cs308["id"]

        cs308_topics = [
            ("OSI & TCP/IP Layer Models", "Protocol stack, headers encapsulation, PDU concepts", -3, 45, "EASY", "LOW", "INTERMEDIATE", 4, "COMPLETED"),
            ("IPv4/IPv6 Subnetting & CIDR", "VLSM calculations, network/broadcast IDs, prefix notation", 20, 60, "MEDIUM", "MEDIUM", "BASIC", 4, "COMPLETED"),
            ("Routing Protocols (OSPF & BGP)", "Link-state vs distance-vector, autonomous systems", 22, 60, "MEDIUM", "MEDIUM", "BASIC", 3, "IN_PROGRESS"),
            ("Transport Layer (TCP 3-Way Handshake)", "Flow control, sliding window, congestion control algorithms", 24, 60, "MEDIUM", "HIGH", "BASIC", 3, "PENDING"),
        ]

        task_ids_cs308 = []
        for title, desc, days_ahead, dur, diff, prio, prior, conf, tstatus in cs308_topics:
            deadline_dt = (now + timedelta(days=days_ahead)).strftime("%Y-%m-%d 23:59:59")
            Task.create(student_id, cs308_id, title, desc, deadline_dt, dur, diff, prio, prior, conf)
            t_row = query_one("SELECT id FROM tasks WHERE user_id = :uid AND title = :tt", {"uid": student_id, "tt": title})
            if tstatus != "PENDING":
                Task.update_status(t_row["id"], student_id, tstatus)
            task_ids_cs308.append(t_row["id"])

        exam_cs308_date = (now + timedelta(days=25)).strftime("%Y-%m-%d 10:00:00")
        Exam.create(
            user_id=student_id,
            subject_id=cs308_id,
            title="Networks Practical Lab Exam",
            exam_type="FINAL",
            exam_date=exam_cs308_date,
            target_score_percentage=85.0,
            weightage_in_course=20.0
        )
        exam_cs308 = query_one("SELECT id FROM exams WHERE user_id = :uid AND subject_id = :sid", {"uid": student_id, "sid": cs308_id})
        exam_cs308_id = exam_cs308["id"]

        for tid in task_ids_cs308:
            execute("UPDATE tasks SET exam_id = :eid WHERE id = :tid", {"eid": exam_cs308_id, "tid": tid})

        StudySession.quick_log(student_id, cs308_id, "Subnetting & CIDR Exercises", 45, focus_rating=4, distraction_level="LOW", energy_level="MEDIUM", session_time=(now - timedelta(days=1)).strftime("%Y-%m-%d 14:00:00"))

        cn_assessment = RadarService.evaluate_exam(student_id, exam_cs308_id, save_to_db=True)
        print(f"  -> Evaluated CS308: Risk Level = {cn_assessment['risk_level']} ({cn_assessment['readiness_score']}%)")

        # -----------------------------------------------------------------
        # 5. Generate Proactive Notifications
        # -----------------------------------------------------------------
        print("\n[*] Synthesizing proactive notifications & early warning alerts...")
        Notification.generate_system_alerts(student_id)
        notif_count = Notification.count_unread(student_id)
        print(f"  -> Generated {notif_count} active in-app alerts.")

        print("\n=======================================================")
        print("[SUCCESS] FYP PRESENTATION DEMO SEEDING COMPLETED!")
        print("=======================================================")
        print("Enrolled Students for FYP Presentation Showcase:")
        print(f"  1. Primary Showcase Student: {DEMO_STUDENT['full_name']}")
        print(f"     * URL:      http://127.0.0.1:5000/app/login")
        print(f"     * Username: {DEMO_STUDENT['username']} (or demo_student)")
        print(f"     * Email:    {DEMO_STUDENT['email']}")
        print(f"     * Password: {DEMO_STUDENT['password']}")
        print(f"  2. Partner Student Account:  {SECOND_STUDENT['full_name']}")
        print(f"     * URL:      http://127.0.0.1:5000/app/login")
        print(f"     * Username: {SECOND_STUDENT['username']}")
        print(f"     * Email:    {SECOND_STUDENT['email']}")
        print(f"     * Password: {SECOND_STUDENT['password']}")
        print("Showcase Summary for Shahzaib Jameel:")
        print("  1. CS301 (Data Structures)     -> HIGH RISK   (Readiness: ~40%, 3 days left, live recovery plan)")
        print("  2. CS304 (Database Systems)     -> MEDIUM RISK (Readiness: ~65%, 10 days left)")
        print("  3. SE301 (Software Engineering) -> LOW RISK    (Readiness: ~85%, 18 days left)")
        print("  4. CS308 (Computer Networks)    -> LOW RISK    (Readiness: ~85%, 25 days left)")
        print(f"  * Scheduled Session for Today: Graph Traversals & BFS Implementation")
        print(f"  * Missed Session Flagged:      Missed AVL Trees Practice")
        print(f"  * Active In-App Alerts:         {notif_count} unread notifications")
        print("=======================================================\n")


if __name__ == "__main__":
    run_fyp_demo_seeder()
