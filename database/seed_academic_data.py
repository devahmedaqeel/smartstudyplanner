"""
Academic Data Seeder (Subjects & Syllabus Topics)
-------------------------------------------------
Seeds realistic academic semester courses and syllabus topics with cognitive parameters
(difficulty, priority, prior knowledge, confidence ratings, and status).
Provides sample data for local student testing and FYP supervisor defense demonstrations.
"""

import os
import sys
from datetime import datetime, timedelta

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core import query, query_one, execute
from app.models.user import User
from app.models.subject import Subject
from app.models.task import Task
from app.models.exam import Exam

SAMPLE_EXAMS = [
    {
        "subject_code": "CS301",
        "title": "DSA Midterm Assessment",
        "exam_type": "MIDTERM",
        "days_ahead": 4,
        "target_score_percentage": 85.0,
        "weightage_in_course": 30.0,
        "topics_to_link": [
            "Asymptotic Analysis & Big-O Notation",
            "Sorting & Searching Algorithms",
            "Binary Search Trees & AVL Balancing"
        ]
    },
    {
        "subject_code": "CS301",
        "title": "DSA Comprehensive Final Exam",
        "exam_type": "FINAL",
        "days_ahead": 28,
        "target_score_percentage": 90.0,
        "weightage_in_course": 45.0,
        "topics_to_link": [
            "Graph Traversals (BFS & DFS)",
            "Dynamic Programming & Memoization"
        ]
    },
    {
        "subject_code": "CS304",
        "title": "DBMS Midterm Examination",
        "exam_type": "MIDTERM",
        "days_ahead": 10,
        "target_score_percentage": 80.0,
        "weightage_in_course": 25.0,
        "topics_to_link": [
            "SQL Complex Queries & Aggregations",
            "Relational Algebra & Schema Design"
        ]
    },
    {
        "subject_code": "CS306",
        "title": "OS Systems Practical Lab Exam",
        "exam_type": "LAB_EXAM",
        "days_ahead": 2,
        "target_score_percentage": 90.0,
        "weightage_in_course": 20.0,
        "topics_to_link": [
            "CPU Scheduling Algorithms",
            "Process Synchronization & Semaphores"
        ]
    },
    {
        "subject_code": "SE302",
        "title": "Software Architecture Milestone Presentation",
        "exam_type": "PRESENTATION",
        "days_ahead": 7,
        "target_score_percentage": 95.0,
        "weightage_in_course": 20.0,
        "topics_to_link": [
            "Agile Scrum Lifecycle & Sprint Planning",
            "Software Architectural Patterns"
        ]
    }
]


SAMPLE_COURSES = [
    {
        "name": "Data Structures & Algorithms",
        "code": "CS301",
        "color_accent": "#2563eb",
        "credit_hours": 4,
        "difficulty_baseline": 4,
        "weekly_target_hours": 6.0,
        "target_grade": "A",
        "topics": [
            {
                "title": "Asymptotic Analysis & Big-O Notation",
                "description": "Growth rates, master theorem for divide-and-conquer, best/average/worst case bounds.",
                "difficulty": "EASY",
                "priority": "LOW",
                "prior_knowledge": "INTERMEDIATE",
                "confidence_rating": 5,
                "estimated_duration_minutes": 45,
                "task_status": "COMPLETED",
                "days_ahead": -3
            },
            {
                "title": "Sorting & Searching Algorithms",
                "description": "Quicksort pivot analysis, Mergesort space complexity, and binary search variants.",
                "difficulty": "MEDIUM",
                "priority": "MEDIUM",
                "prior_knowledge": "BASIC",
                "confidence_rating": 4,
                "estimated_duration_minutes": 60,
                "task_status": "COMPLETED",
                "days_ahead": -1
            },
            {
                "title": "Binary Search Trees & AVL Balancing",
                "description": "Tree rotations, insertion/deletion rebalancing, height-balanced invariant proofs.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 2,
                "estimated_duration_minutes": 90,
                "task_status": "IN_PROGRESS",
                "days_ahead": 4
            },
            {
                "title": "Graph Traversals (BFS & DFS)",
                "description": "Cycle detection in directed graphs, topological sorting, and shortest path in unweighted graphs.",
                "difficulty": "MEDIUM",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 3,
                "estimated_duration_minutes": 75,
                "task_status": "PENDING",
                "days_ahead": 8
            },
            {
                "title": "Dynamic Programming & Memoization",
                "description": "Optimal substructure, overlapping subproblems, 0/1 Knapsack and Longest Common Subsequence.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "NONE",
                "confidence_rating": 2,
                "estimated_duration_minutes": 90,
                "task_status": "PENDING",
                "days_ahead": 14
            }
        ]
    },
    {
        "name": "Database Management Systems",
        "code": "CS304",
        "color_accent": "#059669",
        "credit_hours": 3,
        "difficulty_baseline": 3,
        "weekly_target_hours": 5.0,
        "target_grade": "A",
        "topics": [
            {
                "title": "SQL Complex Queries & Aggregations",
                "description": "Window functions, subqueries, group by having, and multi-table outer joins.",
                "difficulty": "EASY",
                "priority": "HIGH",
                "prior_knowledge": "INTERMEDIATE",
                "confidence_rating": 5,
                "estimated_duration_minutes": 60,
                "task_status": "COMPLETED",
                "days_ahead": -2
            },
            {
                "title": "Relational Algebra & Schema Design",
                "description": "Selection, projection, Cartesian product, theta join, and division operator proofs.",
                "difficulty": "MEDIUM",
                "priority": "MEDIUM",
                "prior_knowledge": "BASIC",
                "confidence_rating": 3,
                "estimated_duration_minutes": 60,
                "task_status": "IN_PROGRESS",
                "days_ahead": 5
            },
            {
                "title": "Database Normalization (1NF to BCNF)",
                "description": "Functional dependencies, candidate key algorithms, lossless-join decomposition.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 2,
                "estimated_duration_minutes": 90,
                "task_status": "PENDING",
                "days_ahead": 10
            },
            {
                "title": "ACID Properties & Concurrency Control",
                "description": "Conflict serializability, Two-Phase Locking (2PL), deadlock prevention, and timestamp ordering.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "NONE",
                "confidence_rating": 2,
                "estimated_duration_minutes": 75,
                "task_status": "PENDING",
                "days_ahead": 16
            }
        ]
    },
    {
        "name": "Operating Systems",
        "code": "CS306",
        "color_accent": "#4f46e5",
        "credit_hours": 4,
        "difficulty_baseline": 4,
        "weekly_target_hours": 6.0,
        "target_grade": "B+",
        "topics": [
            {
                "title": "CPU Scheduling Algorithms",
                "description": "FCFS, SJF, Round Robin with quantum evaluation, priority inversion problems.",
                "difficulty": "MEDIUM",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 4,
                "estimated_duration_minutes": 60,
                "task_status": "COMPLETED",
                "days_ahead": -4
            },
            {
                "title": "Process Synchronization & Semaphores",
                "description": "Critical section problem, Peterson's algorithm, mutex locks, and Dining Philosophers problem.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 2,
                "estimated_duration_minutes": 90,
                "task_status": "IN_PROGRESS",
                "days_ahead": 6
            },
            {
                "title": "Deadlock Detection & Banker's Algorithm",
                "description": "Resource allocation graphs, safety algorithm, resource-request algorithm.",
                "difficulty": "HARD",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 3,
                "estimated_duration_minutes": 75,
                "task_status": "PENDING",
                "days_ahead": 12
            },
            {
                "title": "Virtual Memory & Page Replacement",
                "description": "Demand paging, page fault handling, FIFO, LRU, Optimal page replacement, and thrashing.",
                "difficulty": "HARD",
                "priority": "MEDIUM",
                "prior_knowledge": "NONE",
                "confidence_rating": 2,
                "estimated_duration_minutes": 80,
                "task_status": "PENDING",
                "days_ahead": 18
            }
        ]
    },
    {
        "name": "Software Engineering & Architecture",
        "code": "SE302",
        "color_accent": "#d97706",
        "credit_hours": 3,
        "difficulty_baseline": 2,
        "weekly_target_hours": 4.0,
        "target_grade": "A",
        "topics": [
            {
                "title": "Agile Scrum Lifecycle & Sprint Planning",
                "description": "User stories, acceptance criteria, story points estimation, and daily standups.",
                "difficulty": "EASY",
                "priority": "LOW",
                "prior_knowledge": "INTERMEDIATE",
                "confidence_rating": 5,
                "estimated_duration_minutes": 45,
                "task_status": "COMPLETED",
                "days_ahead": -5
            },
            {
                "title": "Software Architectural Patterns",
                "description": "Layered architecture, MVC, Event-Driven architecture, Microservices trade-offs.",
                "difficulty": "MEDIUM",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 4,
                "estimated_duration_minutes": 60,
                "task_status": "IN_PROGRESS",
                "days_ahead": 7
            },
            {
                "title": "Software Testing & CI/CD Pipelines",
                "description": "Unit testing, integration testing, boundary value analysis, automated build pipelines.",
                "difficulty": "MEDIUM",
                "priority": "HIGH",
                "prior_knowledge": "BASIC",
                "confidence_rating": 3,
                "estimated_duration_minutes": 60,
                "task_status": "PENDING",
                "days_ahead": 15
            }
        ]
    }
]


def ensure_demo_student():
    """Ensure default student accounts exist for Shahzaib Jameel and Ahsan Faryad."""
    student = query_one("SELECT * FROM users WHERE username = 'shahzaib' OR email = 'shahzaib@planner.local' OR username = 'demo_student'")
    if not student:
        print("Creating default student account for Shahzaib Jameel (shahzaib@planner.local / Password123!) ...")
        User.create(
            username="shahzaib",
            email="shahzaib@planner.local",
            password="Password123!",
            full_name="Shahzaib Jameel",
            role="student",
            preferred_daily_hours=3.5,
            preferred_timeslot="Evening",
            session_duration_minutes=45,
            pace_factor=1.0,
            max_daily_capacity_hours=6.0
        )
        student = query_one("SELECT * FROM users WHERE username = 'shahzaib'")
        print("[SUCCESS] Student account created: Shahzaib Jameel (shahzaib@planner.local)")
    else:
        execute("UPDATE users SET full_name = 'Shahzaib Jameel' WHERE id = :id", {"id": student["id"]})

    # Ensure secondary student Ahsan Faryad also exists
    ahsan = query_one("SELECT * FROM users WHERE username = 'ahsan' OR email = 'ahsan@planner.local'")
    if not ahsan:
        print("Creating student account for Ahsan Faryad (ahsan@planner.local / Password123!) ...")
        User.create(
            username="ahsan",
            email="ahsan@planner.local",
            password="Password123!",
            full_name="Ahsan Faryad",
            role="student",
            preferred_daily_hours=3.0,
            preferred_timeslot="Morning",
            session_duration_minutes=45,
            pace_factor=1.0,
            max_daily_capacity_hours=6.0
        )
        print("[SUCCESS] Student account created: Ahsan Faryad (ahsan@planner.local)")
    else:
        execute("UPDATE users SET full_name = 'Ahsan Faryad' WHERE id = :id", {"id": ahsan["id"]})

    return student


def seed_academic_data_for_user(user_id, student_name):
    """Seed sample courses and syllabus topics for a specific student."""
    print(f"\n[INFO] Checking academic records for student #{user_id} ({student_name}) ...")

    subjects_created = 0
    topics_created = 0

    now = datetime.now()

    for course_data in SAMPLE_COURSES:
        # Check if subject already exists for this student
        existing_sub = query_one(
            "SELECT id FROM subjects WHERE user_id = :uid AND name = :name",
            {"uid": user_id, "name": course_data["name"]}
        )

        if not existing_sub:
            Subject.create(
                user_id=user_id,
                name=course_data["name"],
                code=course_data["code"],
                color_accent=course_data["color_accent"],
                credit_hours=course_data["credit_hours"],
                difficulty_baseline=course_data["difficulty_baseline"],
                weekly_target_hours=course_data["weekly_target_hours"],
                target_grade=course_data["target_grade"]
            )
            sub_id = query_one(
                "SELECT id FROM subjects WHERE user_id = :uid AND name = :name",
                {"uid": user_id, "name": course_data["name"]}
            )["id"]
            subjects_created += 1
            print(f"  + Added Subject: {course_data['name']} ({course_data['code']})")
        else:
            sub_id = existing_sub["id"]

        # Seed topics for this subject
        for t in course_data["topics"]:
            existing_task = query_one(
                "SELECT id FROM tasks WHERE user_id = :uid AND subject_id = :sid AND title = :title",
                {"uid": user_id, "sid": sub_id, "title": t["title"]}
            )

            if not existing_task:
                deadline_dt = (now + timedelta(days=t["days_ahead"])).strftime("%Y-%m-%d %H:%M:%S")

                Task.create(
                    user_id=user_id,
                    subject_id=sub_id,
                    title=t["title"],
                    description=t["description"],
                    deadline=deadline_dt,
                    estimated_duration_minutes=t["estimated_duration_minutes"],
                    difficulty=t["difficulty"],
                    priority=t["priority"],
                    prior_knowledge=t["prior_knowledge"],
                    confidence_rating=t["confidence_rating"]
                )

                # Fetch inserted task id and set realistic progress status
                created_t = query_one(
                    "SELECT id FROM tasks WHERE user_id = :uid AND subject_id = :sid AND title = :title",
                    {"uid": user_id, "sid": sub_id, "title": t["title"]}
                )

                if t["task_status"] != "PENDING":
                    Task.update_status(created_t["id"], user_id, t["task_status"])

                topics_created += 1

    print(f"[SUMMARY] Student #{user_id}: {subjects_created} new subjects, {topics_created} new syllabus topics added.")


def seed_exams_for_user(user_id, student_name):
    """Seed sample scheduled assessments and link relevant topics."""
    print(f"\n[INFO] Checking exam milestones for student #{user_id} ({student_name}) ...")
    exams_created = 0
    now = datetime.now()

    for ex_data in SAMPLE_EXAMS:
        # Find subject by code
        sub = query_one(
            "SELECT id FROM subjects WHERE user_id = :uid AND code = :code",
            {"uid": user_id, "code": ex_data["subject_code"]}
        )
        if not sub:
            continue

        # Check if exam already exists
        existing_exam = query_one(
            "SELECT id FROM exams WHERE user_id = :uid AND title = :title",
            {"uid": user_id, "title": ex_data["title"]}
        )

        if not existing_exam:
            exam_dt = (now + timedelta(days=ex_data["days_ahead"])).strftime("%Y-%m-%d %H:%M:%S")
            Exam.create(
                user_id=user_id,
                subject_id=sub["id"],
                title=ex_data["title"],
                exam_type=ex_data["exam_type"],
                exam_date=exam_dt,
                target_score_percentage=ex_data["target_score_percentage"],
                weightage_in_course=ex_data["weightage_in_course"]
            )
            created_exam = query_one(
                "SELECT id FROM exams WHERE user_id = :uid AND title = :title",
                {"uid": user_id, "title": ex_data["title"]}
            )
            exam_id = created_exam["id"]
            exams_created += 1
            print(f"  + Added Assessment: {ex_data['title']} ({ex_data['exam_type']}, in {ex_data['days_ahead']} days)")

            # Link specified topics
            for top_title in ex_data["topics_to_link"]:
                execute(
                    "UPDATE tasks SET exam_id = :eid, updated_at = CURRENT_TIMESTAMP WHERE user_id = :uid AND title = :tt",
                    {"eid": exam_id, "uid": user_id, "tt": top_title}
                )
        else:
            exam_id = existing_exam["id"]
            # Ensure topics are linked if not yet
            for top_title in ex_data["topics_to_link"]:
                execute(
                    "UPDATE tasks SET exam_id = :eid, updated_at = CURRENT_TIMESTAMP WHERE user_id = :uid AND title = :tt AND exam_id IS NULL",
                    {"eid": exam_id, "uid": user_id, "tt": top_title}
                )

    print(f"[SUMMARY] Student #{user_id}: {exams_created} new exams scheduled.")


def seed_sessions_for_user(user_id, student_name):
    """Seed realistic past completed sessions, missed session, and upcoming blocks."""
    print(f"\n[SEED SESSIONS] Seeding study sessions for {student_name} (ID: {user_id})...")
    now = datetime.now()

    sample_sessions = [
        {
            "title": "Big-O Analysis Deep Dive",
            "subject_code": "CS201",
            "task_title": "Asymptotic Analysis & Big-O Notation",
            "days_offset": -4,
            "duration": 45,
            "actual_duration": 45,
            "session_status": "COMPLETED",
            "focus_rating": 5,
            "distraction_level": "NONE",
            "energy_level": "HIGH",
            "notes": "Mastered Master Theorem cases 1, 2, and 3. Solved recurrence trees."
        },
        {
            "title": "SQL Relational Model & Queries",
            "subject_code": "CS304",
            "task_title": "Relational Algebra & SQL DDL/DML",
            "days_offset": -3,
            "duration": 60,
            "actual_duration": 60,
            "session_status": "COMPLETED",
            "focus_rating": 4,
            "distraction_level": "LOW",
            "energy_level": "MEDIUM",
            "notes": "Solved 10 query exercises on aggregate functions and inner/outer joins."
        },
        {
            "title": "Sorting Algorithms Benchmark",
            "subject_code": "CS201",
            "task_title": "Sorting & Searching Algorithms",
            "days_offset": -2,
            "duration": 60,
            "actual_duration": 50,
            "session_status": "COMPLETED",
            "focus_rating": 4,
            "distraction_level": "LOW",
            "energy_level": "MEDIUM",
            "notes": "Traced Quicksort Lomuto partition scheme and Mergesort space complexity."
        },
        {
            "title": "Missed Evening Review Block",
            "subject_code": "CS201",
            "task_title": "Binary Search Trees & AVL Balancing",
            "days_offset": -1,
            "duration": 45,
            "actual_duration": 0,
            "session_status": "MISSED",
            "focus_rating": 1,
            "distraction_level": "HIGH",
            "energy_level": "LOW",
            "notes": "Got held up with university lab submission. Auto-flagged for recovery."
        },
        {
            "title": "AVL Trees Rebalancing Practice",
            "subject_code": "CS201",
            "task_title": "Binary Search Trees & AVL Balancing",
            "days_offset": 0,
            "duration": 60,
            "actual_duration": 0,
            "session_status": "SCHEDULED",
            "focus_rating": 3,
            "distraction_level": "LOW",
            "energy_level": "MEDIUM",
            "notes": "Practice Single Left, Single Right, Left-Right, and Right-Left rotations."
        },
        {
            "title": "Database Normalization Workshop",
            "subject_code": "CS304",
            "task_title": "Normalization (1NF, 2NF, 3NF, BCNF)",
            "days_offset": 1,
            "duration": 75,
            "actual_duration": 0,
            "session_status": "SCHEDULED",
            "focus_rating": 3,
            "distraction_level": "LOW",
            "energy_level": "MEDIUM",
            "notes": "Decomposition of relations with lossy vs lossless join proofs."
        }
    ]

    sessions_created = 0
    for sess in sample_sessions:
        existing = query_one(
            "SELECT id FROM study_sessions WHERE user_id = :uid AND title = :title",
            {"uid": user_id, "title": sess["title"]}
        )
        if existing:
            continue

        # Find subject
        sub = query_one(
            "SELECT id FROM subjects WHERE user_id = :uid AND code = :code",
            {"uid": user_id, "code": sess["subject_code"]}
        )
        if not sub:
            continue

        # Find optional task
        task = query_one(
            "SELECT id FROM tasks WHERE user_id = :uid AND title = :tt",
            {"uid": user_id, "tt": sess["task_title"]}
        )
        task_id = task["id"] if task else None

        sess_time = (now + timedelta(days=sess["days_offset"], hours=2)).strftime("%Y-%m-%d %H:%M:%S")
        end_time = (now + timedelta(days=sess["days_offset"], hours=2, minutes=sess["duration"])).strftime("%Y-%m-%d %H:%M:%S")

        execute("""
            INSERT INTO study_sessions (
                user_id, subject_id, task_id, title,
                start_time, end_time, duration_minutes,
                actual_duration_minutes, session_status,
                focus_rating, distraction_level, energy_level,
                notes, status
            )
            VALUES (
                :uid, :sid, :tid, :title,
                :start_time, :end_time, :dur,
                :act_dur, :status,
                :focus, :dist, :energy,
                :notes, 1
            )
        """, {
            "uid": user_id,
            "sid": sub["id"],
            "tid": task_id,
            "title": sess["title"],
            "start_time": sess_time,
            "end_time": end_time,
            "dur": sess["duration"],
            "act_dur": sess["actual_duration"],
            "status": sess["session_status"],
            "focus": sess["focus_rating"],
            "dist": sess["distraction_level"],
            "energy": sess["energy_level"],
            "notes": sess["notes"]
        })
        sessions_created += 1
        print(f"  + Added Session: {sess['title']} ({sess['session_status']}, {sess['duration']}m)")

    print(f"[SUMMARY] Student #{user_id}: {sessions_created} study sessions seeded.")


def run_seeder():
    """Main seeder runner for subjects, syllabus tasks, exams, and study sessions."""
    print("==================================================")
    print("  SEEDING ACADEMIC SUBJECTS, TOPICS, EXAMS & SESSIONS ")
    print("==================================================")

    # 1. Ensure default demo student exists
    demo_student = ensure_demo_student()

    # 2. Fetch all student accounts in database
    students = query("SELECT id, username, full_name FROM users WHERE role = 'student'")

    for s in students:
        seed_academic_data_for_user(s["id"], s["full_name"])
        seed_exams_for_user(s["id"], s["full_name"])
        seed_sessions_for_user(s["id"], s["full_name"])

    print("\n==================================================")
    print("  ACADEMIC SEEDING COMPLETE SUCCESSFULLY          ")
    print("==================================================")




if __name__ == "__main__":
    from run import create_app
    app = create_app()
    with app.app_context():
        run_seeder()
