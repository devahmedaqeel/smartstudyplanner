"""
Exam Model
----------
Handles exam assessment targets, deadlines, course weightages, and syllabus coverage
using direct raw SQL queries with student isolation.
"""

from datetime import datetime
from core import query, query_one, execute


class Exam:
    """Exam / Assessment Model - Direct Raw SQL Operations."""

    EXAM_TYPES = ["MIDTERM", "FINAL", "QUIZ", "LAB_EXAM", "PRESENTATION"]

    EXAM_TYPE_MAP = {
        "MIDTERM": {"label": "Midterm Exam", "badge": "warning", "icon": "bi-file-earmark-text"},
        "FINAL": {"label": "Final Exam", "badge": "danger", "icon": "bi-award-fill"},
        "QUIZ": {"label": "Quiz / Class Test", "badge": "info", "icon": "bi-question-circle-fill"},
        "LAB_EXAM": {"label": "Lab / Practical Exam", "badge": "primary", "icon": "bi-laptop"},
        "PRESENTATION": {"label": "Oral / Presentation", "badge": "secondary", "icon": "bi-person-video3"}
    }

    @staticmethod
    def get_by_user(user_id, subject_id=None, status=1, exam_type=None, search=None, timeframe=None):
        """
        Fetch all exams for a student, ordered by date:
        - subject_id: filter by specific academic course
        - status: active (1) or archived (0)
        - exam_type: MIDTERM, FINAL, QUIZ, LAB_EXAM, PRESENTATION
        - search: search keyword in title
        - timeframe: 'upcoming' (future/today) or 'past'
        Computes days_remaining, urgency status, and linked syllabus topic counts.
        """
        sql = """
            SELECT 
                e.*,
                s.name AS subject_name,
                s.code AS subject_code,
                s.color_accent,
                CAST(ROUND(JULIANDAY(e.exam_date) - JULIANDAY('now')) AS INTEGER) AS days_remaining,
                COUNT(t.id) AS topic_count,
                SUM(CASE WHEN t.task_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_topics_count,
                r.readiness_score,
                r.risk_level
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            LEFT JOIN tasks t ON t.exam_id = e.id AND t.status = 1
            LEFT JOIN risk_assessments r ON r.exam_id = e.id AND r.status = 1
            WHERE e.user_id = :user_id
        """
        params = {"user_id": user_id}

        if status is not None:
            sql += " AND e.status = :status"
            params["status"] = int(status)

        if subject_id:
            sql += " AND e.subject_id = :subject_id"
            params["subject_id"] = int(subject_id)

        if exam_type and exam_type.upper() in Exam.EXAM_TYPES:
            sql += " AND e.exam_type = :exam_type"
            params["exam_type"] = exam_type.upper()

        if search and search.strip():
            sql += " AND (e.title LIKE :search OR s.name LIKE :search)"
            params["search"] = f"%{search.strip()}%"

        if timeframe == "upcoming":
            sql += " AND datetime(e.exam_date) >= datetime('now', '-1 day')"
        elif timeframe == "past":
            sql += " AND datetime(e.exam_date) < datetime('now', '-1 day')"

        sql += " GROUP BY e.id ORDER BY e.exam_date ASC"
        exams = query(sql, params)

        # Enhance each exam record with helper calculations
        for exam in exams:
            days = exam["days_remaining"]
            exam["is_past"] = 1 if days < 0 else 0
            exam["is_today"] = 1 if days == 0 else 0
            exam["is_urgent"] = 1 if 0 <= days <= 3 else 0

            # Urgency badge info
            if days < 0:
                exam["urgency_label"] = "Past Assessment"
                exam["urgency_badge"] = "secondary"
            elif days == 0:
                exam["urgency_label"] = "Today!"
                exam["urgency_badge"] = "danger"
            elif days <= 3:
                exam["urgency_label"] = f"{days} Day{'s' if days > 1 else ''} Left (Urgent)"
                exam["urgency_badge"] = "danger"
            elif days <= 7:
                exam["urgency_label"] = f"{days} Days Left (Approaching)"
                exam["urgency_badge"] = "warning"
            else:
                exam["urgency_label"] = f"In {days} Days"
                exam["urgency_badge"] = "success"

            # Coverage calculation
            t_count = exam["topic_count"] or 0
            c_count = exam["completed_topics_count"] or 0
            exam["coverage_rate"] = round((c_count / t_count * 100), 1) if t_count > 0 else 0.0

        return exams

    @staticmethod
    def find_by_id(exam_id, user_id=None):
        """Find a single exam by ID, joined with subject, risk, and syllabus coverage."""
        sql = """
            SELECT 
                e.*,
                s.name AS subject_name,
                s.code AS subject_code,
                s.color_accent,
                CAST(ROUND(JULIANDAY(e.exam_date) - JULIANDAY('now')) AS INTEGER) AS days_remaining,
                COUNT(t.id) AS topic_count,
                SUM(CASE WHEN t.task_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_topics_count,
                r.readiness_score,
                r.risk_level,
                r.id AS risk_assessment_id
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            LEFT JOIN tasks t ON t.exam_id = e.id AND t.status = 1
            LEFT JOIN risk_assessments r ON r.exam_id = e.id AND r.status = 1
            WHERE e.id = :id AND e.status = 1
        """
        params = {"id": exam_id}
        if user_id:
            sql += " AND e.user_id = :user_id"
            params["user_id"] = user_id

        sql += " GROUP BY e.id"
        exam = query_one(sql, params)

        if not exam:
            return None

        days = exam["days_remaining"]
        exam["is_past"] = 1 if days < 0 else 0
        exam["is_today"] = 1 if days == 0 else 0
        exam["is_urgent"] = 1 if 0 <= days <= 3 else 0

        if days < 0:
            exam["urgency_label"] = "Past Assessment"
            exam["urgency_badge"] = "secondary"
        elif days == 0:
            exam["urgency_label"] = "Today!"
            exam["urgency_badge"] = "danger"
        elif days <= 3:
            exam["urgency_label"] = f"{days} Day{'s' if days > 1 else ''} Left (Urgent)"
            exam["urgency_badge"] = "danger"
        elif days <= 7:
            exam["urgency_label"] = f"{days} Days Left (Approaching)"
            exam["urgency_badge"] = "warning"
        else:
            exam["urgency_label"] = f"In {days} Days"
            exam["urgency_badge"] = "success"

        t_count = exam["topic_count"] or 0
        c_count = exam["completed_topics_count"] or 0
        exam["coverage_rate"] = round((c_count / t_count * 100), 1) if t_count > 0 else 0.0

        return exam

    @staticmethod
    def create(user_id, subject_id, title, exam_type="FINAL", exam_date=None,
               target_score_percentage=85.0, weightage_in_course=40.0):
        """Insert a new exam schedule."""
        clean_type = exam_type.upper() if exam_type and exam_type.upper() in Exam.EXAM_TYPES else "FINAL"

        try:
            target = max(1.0, min(100.0, float(target_score_percentage or 85.0)))
        except (ValueError, TypeError):
            target = 85.0

        try:
            weight = max(1.0, min(100.0, float(weightage_in_course or 40.0)))
        except (ValueError, TypeError):
            weight = 40.0

        sql = """
            INSERT INTO exams (
                user_id, subject_id, title, exam_type, exam_date,
                target_score_percentage, weightage_in_course, status
            )
            VALUES (
                :user_id, :subject_id, :title, :exam_type, :exam_date,
                :target_score, :weightage, 1
            )
        """
        return execute(sql, {
            "user_id": user_id,
            "subject_id": int(subject_id),
            "title": title.strip(),
            "exam_type": clean_type,
            "exam_date": exam_date,
            "target_score": target,
            "weightage": weight
        })

    @staticmethod
    def update(exam_id, user_id, subject_id, title, exam_type, exam_date,
               target_score_percentage, weightage_in_course):
        """Update an existing exam owned by the student."""
        clean_type = exam_type.upper() if exam_type and exam_type.upper() in Exam.EXAM_TYPES else "FINAL"

        try:
            target = max(1.0, min(100.0, float(target_score_percentage or 85.0)))
        except (ValueError, TypeError):
            target = 85.0

        try:
            weight = max(1.0, min(100.0, float(weightage_in_course or 40.0)))
        except (ValueError, TypeError):
            weight = 40.0

        sql = """
            UPDATE exams
            SET subject_id = :subject_id,
                title = :title,
                exam_type = :exam_type,
                exam_date = :exam_date,
                target_score_percentage = :target_score,
                weightage_in_course = :weightage,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {
            "id": exam_id,
            "user_id": user_id,
            "subject_id": int(subject_id),
            "title": title.strip(),
            "exam_type": clean_type,
            "exam_date": exam_date,
            "target_score": target,
            "weightage": weight
        })

    @staticmethod
    def delete(exam_id, user_id):
        """
        Delete an exam strictly scoped to the student.
        Unlinks associated syllabus topics (exam_id = NULL) to protect learning progress.
        """
        # Unlink associated topics
        execute(
            "UPDATE tasks SET exam_id = NULL, updated_at = CURRENT_TIMESTAMP WHERE exam_id = :id AND user_id = :user_id",
            {"id": exam_id, "user_id": user_id}
        )

        # Delete risk assessments for this exam
        execute(
            "DELETE FROM risk_assessments WHERE exam_id = :id AND user_id = :user_id",
            {"id": exam_id, "user_id": user_id}
        )

        return execute(
            "DELETE FROM exams WHERE id = :id AND user_id = :user_id",
            {"id": exam_id, "user_id": user_id}
        )

    @staticmethod
    def get_summary_stats(user_id):
        """
        Compute aggregate assessment metrics for student:
        Total Exams, Upcoming Exams, Closest Countdown, Urgent Alerts, Average Target Score.
        """
        sql = """
            SELECT 
                COUNT(*) AS total_exams,
                SUM(CASE WHEN datetime(exam_date) >= datetime('now', '-1 day') THEN 1 ELSE 0 END) AS upcoming_exams_count,
                SUM(CASE WHEN CAST(ROUND(JULIANDAY(exam_date) - JULIANDAY('now')) AS INTEGER) BETWEEN 0 AND 3 THEN 1 ELSE 0 END) AS urgent_count,
                AVG(target_score_percentage) AS avg_target_score
            FROM exams
            WHERE user_id = :user_id AND status = 1
        """
        stats = query_one(sql, {"user_id": user_id})

        # Fetch closest upcoming exam
        closest = query_one("""
            SELECT e.title, e.exam_date, s.name as subject_name,
                   CAST(ROUND(JULIANDAY(e.exam_date) - JULIANDAY('now')) AS INTEGER) AS days_remaining
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            WHERE e.user_id = :user_id AND e.status = 1 AND datetime(e.exam_date) >= datetime('now', '-1 day')
            ORDER BY e.exam_date ASC
            LIMIT 1
        """, {"user_id": user_id})

        return {
            "total_exams": stats["total_exams"] if stats and stats["total_exams"] else 0,
            "upcoming_exams_count": stats["upcoming_exams_count"] if stats and stats["upcoming_exams_count"] else 0,
            "urgent_count": stats["urgent_count"] if stats and stats["urgent_count"] else 0,
            "avg_target_score": round(float(stats["avg_target_score"] or 0.0), 1) if stats and stats["avg_target_score"] else 0.0,
            "closest_exam": closest
        }
