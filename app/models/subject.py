"""
Subject Model
-------------
Handles academic course records using direct raw SQL operations.
Provides query isolation scoped strictly to the student user_id.
"""

from core import query, query_one, execute


class Subject:
    """Subject Model - Direct Raw SQL Operations."""

    GRADE_CHOICES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "D", "F"]

    DIFFICULTY_MAP = {
        1: "Very Easy",
        2: "Easy",
        3: "Moderate",
        4: "Challenging",
        5: "Very Hard"
    }

    COLOR_PRESETS = [
        {"name": "Royal Blue", "hex": "#2563eb"},
        {"name": "Indigo", "hex": "#4f46e5"},
        {"name": "Purple", "hex": "#7c3aed"},
        {"name": "Teal", "hex": "#0d9488"},
        {"name": "Emerald Green", "hex": "#059669"},
        {"name": "Amber", "hex": "#d97706"},
        {"name": "Crimson", "hex": "#dc2626"},
        {"name": "Rose Pink", "hex": "#db2777"},
    ]

    @staticmethod
    def get_by_user(user_id, status=None, search=None):
        """
        Fetch all subjects owned by a student with linked topic and exam counts.
        Optionally filters by status (1=active, 0=archived) and search keyword.
        """
        sql = """
            SELECT 
                s.*,
                COUNT(DISTINCT t.id) as topic_count,
                COUNT(DISTINCT e.id) as exam_count
            FROM subjects s
            LEFT JOIN tasks t ON t.subject_id = s.id
            LEFT JOIN exams e ON e.subject_id = s.id
            WHERE s.user_id = :user_id
        """
        params = {"user_id": user_id}

        if status is not None:
            sql += " AND s.status = :status"
            params["status"] = int(status)

        if search:
            sql += " AND (s.name LIKE :search OR s.code LIKE :search)"
            params["search"] = f"%{search.strip()}%"

        sql += " GROUP BY s.id ORDER BY s.status DESC, s.name ASC"
        return query(sql, params)

    @staticmethod
    def find_by_id(subject_id, user_id=None):
        """Find a single subject by ID, optionally scoped to a user."""
        sql = """
            SELECT 
                s.*,
                COUNT(DISTINCT t.id) as topic_count,
                COUNT(DISTINCT e.id) as exam_count
            FROM subjects s
            LEFT JOIN tasks t ON t.subject_id = s.id
            LEFT JOIN exams e ON e.subject_id = s.id
            WHERE s.id = :id
        """
        params = {"id": subject_id}

        if user_id:
            sql += " AND s.user_id = :user_id"
            params["user_id"] = user_id

        sql += " GROUP BY s.id"
        return query_one(sql, params)

    @staticmethod
    def get_summary_stats(user_id):
        """Compute aggregate study load and subject metrics for a student."""
        sql = """
            SELECT 
                COUNT(*) as total_subjects,
                SUM(CASE WHEN status = 1 THEN 1 ELSE 0 END) as active_subjects,
                COALESCE(SUM(CASE WHEN status = 1 THEN weekly_target_hours ELSE 0 END), 0) as total_weekly_hours,
                COALESCE(SUM(CASE WHEN status = 1 THEN credit_hours ELSE 0 END), 0) as total_credits,
                COALESCE(AVG(CASE WHEN status = 1 THEN difficulty_baseline ELSE NULL END), 3.0) as avg_difficulty
            FROM subjects
            WHERE user_id = :user_id
        """
        stats = query_one(sql, {"user_id": user_id})
        if not stats:
            return {
                "total_subjects": 0,
                "active_subjects": 0,
                "total_weekly_hours": 0.0,
                "total_credits": 0,
                "avg_difficulty": 3.0
            }
        return {
            "total_subjects": stats["total_subjects"] or 0,
            "active_subjects": stats["active_subjects"] or 0,
            "total_weekly_hours": round(float(stats["total_weekly_hours"] or 0.0), 1),
            "total_credits": int(stats["total_credits"] or 0),
            "avg_difficulty": round(float(stats["avg_difficulty"] or 3.0), 1)
        }

    @staticmethod
    def create(user_id, name, code=None, color_accent="#2563eb", credit_hours=3, difficulty_baseline=3, weekly_target_hours=5.0, target_grade="A"):
        """Insert a new subject record scoped to the user."""
        sql = """
            INSERT INTO subjects (
                user_id, name, code, color_accent, credit_hours,
                difficulty_baseline, weekly_target_hours, target_grade, status
            )
            VALUES (
                :user_id, :name, :code, :color, :credit_hours,
                :difficulty, :target_hours, :target_grade, 1
            )
        """
        return execute(sql, {
            "user_id": user_id,
            "name": name.strip(),
            "code": code.strip() if code else None,
            "color": color_accent or "#2563eb",
            "credit_hours": int(credit_hours),
            "difficulty": int(difficulty_baseline),
            "target_hours": float(weekly_target_hours),
            "target_grade": target_grade or "A"
        })

    @staticmethod
    def update(subject_id, user_id, name, code, color_accent, credit_hours, difficulty_baseline, weekly_target_hours, target_grade="A"):
        """Update an existing subject owned by the user."""
        sql = """
            UPDATE subjects
            SET name = :name,
                code = :code,
                color_accent = :color,
                credit_hours = :credit_hours,
                difficulty_baseline = :difficulty,
                weekly_target_hours = :target_hours,
                target_grade = :target_grade,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {
            "id": subject_id,
            "user_id": user_id,
            "name": name.strip(),
            "code": code.strip() if code else None,
            "color": color_accent or "#2563eb",
            "credit_hours": int(credit_hours),
            "difficulty": int(difficulty_baseline),
            "target_hours": float(weekly_target_hours),
            "target_grade": target_grade or "A"
        })

    @staticmethod
    def toggle_status(subject_id, user_id):
        """Toggle active (1) and archived (0) status of a subject."""
        sql = """
            UPDATE subjects
            SET status = CASE WHEN status = 1 THEN 0 ELSE 1 END,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {"id": subject_id, "user_id": user_id})

    @staticmethod
    def delete(subject_id, user_id):
        """Delete a subject belonging strictly to the user."""
        return execute(
            "DELETE FROM subjects WHERE id = :id AND user_id = :user_id",
            {"id": subject_id, "user_id": user_id}
        )

