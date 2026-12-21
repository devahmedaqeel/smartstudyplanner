"""
Migration: create_study_planner_tables
--------------------------------------
Laravel-style migration file using standard, readable RAW SQL queries.
Creates and drops all 8 core tables with status (0/1) and updated_at timestamps.
"""

from sqlalchemy import text
from core import db

# =======================================================
# RAW SQL DDL: TABLE CREATION SCHEMAS (up)
# =======================================================
TABLES_UP = [
    (
        "users",
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(64) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(256) NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            role VARCHAR(20) DEFAULT 'student',
            preferred_daily_hours REAL DEFAULT 3.0,
            preferred_timeslot VARCHAR(20) DEFAULT 'Evening',
            session_duration_minutes INTEGER DEFAULT 45,
            pace_factor REAL DEFAULT 1.0,
            max_daily_capacity_hours REAL DEFAULT 6.0,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    ),
    (
        "subjects",
        """
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name VARCHAR(100) NOT NULL,
            code VARCHAR(20),
            color_accent VARCHAR(10) DEFAULT '#4e73df',
            credit_hours INTEGER DEFAULT 3,
            difficulty_baseline INTEGER DEFAULT 3,
            weekly_target_hours REAL DEFAULT 5.0,
            target_grade VARCHAR(5) DEFAULT 'A',
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    ),
    (
        "exams",
        """
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            title VARCHAR(120) NOT NULL,
            exam_type VARCHAR(50) DEFAULT 'FINAL',
            exam_date TIMESTAMP NOT NULL,
            target_score_percentage REAL DEFAULT 85.0,
            weightage_in_course REAL DEFAULT 40.0,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
        );
        """
    ),
    (
        "tasks",
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            exam_id INTEGER,
            title VARCHAR(150) NOT NULL,
            description TEXT,
            deadline TIMESTAMP NOT NULL,
            estimated_duration_minutes INTEGER DEFAULT 60,
            actual_duration_minutes INTEGER DEFAULT 0,
            difficulty VARCHAR(20) DEFAULT 'MEDIUM',
            priority VARCHAR(20) DEFAULT 'MEDIUM',
            prior_knowledge VARCHAR(20) DEFAULT 'BASIC',
            importance_weight REAL DEFAULT 1.0,
            confidence_rating INTEGER DEFAULT 0,
            revision_count INTEGER DEFAULT 0,
            task_status VARCHAR(20) DEFAULT 'PENDING',
            completed_at TIMESTAMP,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE SET NULL
        );
        """
    ),
    (
        "study_sessions",
        """
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            task_id INTEGER,
            title VARCHAR(150) NOT NULL,
            start_time TIMESTAMP NOT NULL,
            end_time TIMESTAMP NOT NULL,
            duration_minutes INTEGER DEFAULT 45,
            actual_duration_minutes INTEGER DEFAULT 0,
            session_status VARCHAR(20) DEFAULT 'SCHEDULED',
            focus_rating INTEGER DEFAULT 3,
            distraction_level VARCHAR(20) DEFAULT 'LOW',
            energy_level VARCHAR(20) DEFAULT 'MEDIUM',
            notes TEXT,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE SET NULL
        );
        """
    ),
    (
        "risk_assessments",
        """
        CREATE TABLE IF NOT EXISTS risk_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            readiness_score REAL NOT NULL,
            risk_level VARCHAR(20) NOT NULL,
            risk_factors TEXT,
            velocity_deficit_hours REAL DEFAULT 0.0,
            uncovered_hard_topics_count INTEGER DEFAULT 0,
            confidence_average REAL DEFAULT 0.0,
            assessment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        );
        """
    ),
    (
        "recovery_plans",
        """
        CREATE TABLE IF NOT EXISTS recovery_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            risk_assessment_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            strategy_summary TEXT NOT NULL,
            recovery_actions TEXT NOT NULL,
            daily_extra_hours_needed REAL DEFAULT 0.0,
            ai_generated INTEGER DEFAULT 0,
            plan_status VARCHAR(20) DEFAULT 'ACTIVE',
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (risk_assessment_id) REFERENCES risk_assessments(id) ON DELETE CASCADE,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        );
        """
    ),
    (
        "notifications",
        """
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title VARCHAR(150) NOT NULL,
            message TEXT NOT NULL,
            type VARCHAR(50) DEFAULT 'deadline',
            is_read INTEGER DEFAULT 0,
            link VARCHAR(255),
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    ),
    (
        "settings",
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(150) NOT NULL DEFAULT 'Smart Study Planner',
            description TEXT,
            email VARCHAR(120),
            address TEXT,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
    ),
    (
        "flashcards",
        """
        CREATE TABLE IF NOT EXISTS flashcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            task_id INTEGER,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            mastery_level VARCHAR(20) DEFAULT 'NEW',
            review_count INTEGER DEFAULT 0,
            last_reviewed_at TIMESTAMP,
            status INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE SET NULL
        );
        """
    ),
]

# =======================================================
# RAW SQL DDL: TABLE DROPS (down)
# =======================================================
TABLES_DOWN = [
    "flashcards",
    "notifications",
    "recovery_plans",
    "risk_assessments",
    "study_sessions",
    "tasks",
    "exams",
    "subjects",
    "settings",
    "users",
]



def up():
    """
    Run migrations (up).
    Executes raw SQL CREATE TABLE statements in dependency order.
    """
    for name, sql in TABLES_UP:
        print(f"  > Migrating: create_{name}_table ... ", end="", flush=True)
        db.session.execute(text(sql))
        db.session.commit()
        print("[DONE]")


def down():
    """
    Reverse migrations (down).
    Executes raw SQL DROP TABLE statements safely by disabling foreign key checks during drop.
    """
    db.session.execute(text("PRAGMA foreign_keys = OFF;"))
    db.session.commit()

    # Drop any leftover tables if they existed previously
    db.session.execute(text("DROP TABLE IF EXISTS quiz_results;"))
    db.session.commit()

    for name in TABLES_DOWN:
        print(f"  < Rolling back: drop_{name}_table ... ", end="", flush=True)
        db.session.execute(text(f"DROP TABLE IF EXISTS {name};"))
        db.session.commit()
        print("[DONE]")

    db.session.execute(text("PRAGMA foreign_keys = ON;"))
    db.session.commit()

