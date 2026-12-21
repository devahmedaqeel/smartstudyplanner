"""
Task Model
----------
Handles student study tasks, syllabus topics, and assignments using raw SQL queries.
Provides query isolation scoped strictly to the student user_id.
"""

from datetime import datetime, timedelta
from core import query, query_one, execute


class Task:
    """Task / Syllabus Topic Model - Direct Raw SQL Operations."""

    DIFFICULTY_CHOICES = ["EASY", "MEDIUM", "HARD"]
    PRIORITY_CHOICES = ["LOW", "MEDIUM", "HIGH"]
    KNOWLEDGE_CHOICES = ["NONE", "BASIC", "INTERMEDIATE"]
    STATUS_CHOICES = ["PENDING", "IN_PROGRESS", "COMPLETED"]

    DIFFICULTY_MAP = {
        "EASY": {"label": "Easy", "badge": "success", "icon": "bi-emoji-smile"},
        "MEDIUM": {"label": "Medium", "badge": "warning", "icon": "bi-emoji-neutral"},
        "HARD": {"label": "Hard", "badge": "danger", "icon": "bi-emoji-frown"}
    }

    PRIORITY_MAP = {
        "LOW": {"label": "Low", "badge": "secondary", "icon": "bi-arrow-down-short"},
        "MEDIUM": {"label": "Medium", "badge": "primary", "icon": "bi-dash"},
        "HIGH": {"label": "High", "badge": "danger", "icon": "bi-arrow-up-short"}
    }

    KNOWLEDGE_MAP = {
        "NONE": {"label": "No Prior Knowledge", "badge": "danger"},
        "BASIC": {"label": "Basic Understanding", "badge": "warning"},
        "INTERMEDIATE": {"label": "Good Familiarity", "badge": "info"}
    }

    STATUS_MAP = {
        "PENDING": {"label": "Pending", "badge": "secondary", "icon": "bi-clock"},
        "IN_PROGRESS": {"label": "In Progress", "badge": "primary", "icon": "bi-play-circle"},
        "COMPLETED": {"label": "Completed", "badge": "success", "icon": "bi-check-circle"}
    }

    @staticmethod
    def get_by_user(user_id, subject_id=None, task_status=None, priority=None, difficulty=None, search=None, status=1):
        """
        Fetch all tasks for a student, with dynamic filters:
        - subject_id: filter by specific course
        - task_status / status: PENDING, IN_PROGRESS, COMPLETED
        - priority: LOW, MEDIUM, HIGH
        - difficulty: EASY, MEDIUM, HARD
        - search: text search across title and description
        - status: active (1) or archived (0)
        """
        sql = """
            SELECT t.*, 
                   s.name AS subject_name, 
                   s.code AS subject_code,
                   s.color_accent,
                   e.title AS exam_title,
                   e.exam_date,
                   CASE 
                       WHEN t.task_status != 'COMPLETED' AND datetime('now') > t.deadline THEN 1 
                       ELSE 0 
                   END AS is_overdue
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            LEFT JOIN exams e ON t.exam_id = e.id
            WHERE t.user_id = :user_id
        """
        params = {"user_id": user_id}

        # Check if status parameter is a task status string (e.g. 'PENDING') or numeric flag
        if status is not None:
            if isinstance(status, str) and status.upper() in Task.STATUS_CHOICES:
                task_status = status.upper()
            elif isinstance(status, (int, str)) and str(status).isdigit():
                sql += " AND t.status = :status"
                params["status"] = int(status)
            else:
                sql += " AND t.status = 1"
        else:
            sql += " AND t.status = 1"

        if subject_id:
            sql += " AND t.subject_id = :subject_id"
            params["subject_id"] = int(subject_id)

        if task_status and str(task_status).upper() in Task.STATUS_CHOICES:
            sql += " AND t.task_status = :task_status"
            params["task_status"] = str(task_status).upper()

        if priority and str(priority).upper() in Task.PRIORITY_CHOICES:
            sql += " AND t.priority = :priority"
            params["priority"] = str(priority).upper()

        if difficulty and str(difficulty).upper() in Task.DIFFICULTY_CHOICES:
            sql += " AND t.difficulty = :difficulty"
            params["difficulty"] = str(difficulty).upper()

        if search and str(search).strip():
            sql += " AND (t.title LIKE :search OR t.description LIKE :search)"
            params["search"] = f"%{str(search).strip()}%"

        sql += " ORDER BY (t.task_status = 'COMPLETED') ASC, t.deadline ASC, (t.priority = 'HIGH') DESC, t.id DESC"
        return query(sql, params)

    @staticmethod
    def find_by_id(task_id, user_id=None):
        """Find a single task by ID, joined with subject and exam details."""
        sql = """
            SELECT t.*, 
                   s.name AS subject_name, 
                   s.code AS subject_code,
                   s.color_accent,
                   e.title AS exam_title,
                   e.exam_date,
                   CASE 
                       WHEN t.task_status != 'COMPLETED' AND datetime('now') > t.deadline THEN 1 
                       ELSE 0 
                   END AS is_overdue
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            LEFT JOIN exams e ON t.exam_id = e.id
            WHERE t.id = :id AND t.status = 1
        """
        params = {"id": task_id}
        if user_id:
            sql += " AND t.user_id = :user_id"
            params["user_id"] = user_id
        return query_one(sql, params)

    @staticmethod
    def create(user_id, subject_id, title, description=None, deadline=None,
               estimated_duration_minutes=60, difficulty="MEDIUM", priority="MEDIUM",
               prior_knowledge="BASIC", confidence_rating=0, importance_weight=1.0, exam_id=None):
        """
        Insert a new syllabus topic / task with cognitive parameters.
        Defaults deadline to 14 days ahead if not explicitly provided.
        """
        if not deadline:
            deadline = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d %H:%M:%S")

        diff = difficulty.upper() if difficulty and difficulty.upper() in Task.DIFFICULTY_CHOICES else "MEDIUM"
        prio = priority.upper() if priority and priority.upper() in Task.PRIORITY_CHOICES else "MEDIUM"
        know = prior_knowledge.upper() if prior_knowledge and prior_knowledge.upper() in Task.KNOWLEDGE_CHOICES else "BASIC"

        try:
            conf = max(0, min(5, int(confidence_rating or 0)))
        except (ValueError, TypeError):
            conf = 0

        try:
            dur = max(5, min(720, int(estimated_duration_minutes or 60)))
        except (ValueError, TypeError):
            dur = 60

        try:
            weight = max(0.1, min(10.0, float(importance_weight or 1.0)))
        except (ValueError, TypeError):
            weight = 1.0

        sql = """
            INSERT INTO tasks (
                user_id, subject_id, exam_id, title, description, deadline, 
                estimated_duration_minutes, actual_duration_minutes, difficulty, 
                priority, prior_knowledge, importance_weight, confidence_rating, 
                revision_count, task_status, status
            )
            VALUES (
                :user_id, :subject_id, :exam_id, :title, :description, :deadline, 
                :duration, 0, :difficulty, :priority, :prior_knowledge, 
                :importance, :confidence, 0, 'PENDING', 1
            )
        """
        return execute(sql, {
            "user_id": user_id,
            "subject_id": int(subject_id),
            "exam_id": int(exam_id) if exam_id else None,
            "title": title.strip(),
            "description": description.strip() if description else None,
            "deadline": deadline,
            "duration": dur,
            "difficulty": diff,
            "priority": prio,
            "prior_knowledge": know,
            "importance": weight,
            "confidence": conf
        })

    @staticmethod
    def update(task_id, user_id, subject_id, title, description=None, deadline=None,
               estimated_duration_minutes=60, difficulty="MEDIUM", priority="MEDIUM",
               prior_knowledge="BASIC", confidence_rating=None, importance_weight=1.0, exam_id=None):
        """Update an existing task owned by the student."""
        diff = difficulty.upper() if difficulty and difficulty.upper() in Task.DIFFICULTY_CHOICES else "MEDIUM"
        prio = priority.upper() if priority and priority.upper() in Task.PRIORITY_CHOICES else "MEDIUM"
        know = prior_knowledge.upper() if prior_knowledge and prior_knowledge.upper() in Task.KNOWLEDGE_CHOICES else "BASIC"

        try:
            dur = max(5, min(720, int(estimated_duration_minutes or 60)))
        except (ValueError, TypeError):
            dur = 60

        try:
            weight = max(0.1, min(10.0, float(importance_weight or 1.0)))
        except (ValueError, TypeError):
            weight = 1.0

        sql = """
            UPDATE tasks
            SET subject_id = :subject_id,
                exam_id = :exam_id,
                title = :title,
                description = :description,
                estimated_duration_minutes = :duration,
                difficulty = :difficulty,
                priority = :priority,
                prior_knowledge = :prior_knowledge,
                importance_weight = :importance,
                updated_at = CURRENT_TIMESTAMP
        """
        params = {
            "id": task_id,
            "user_id": user_id,
            "subject_id": int(subject_id),
            "exam_id": int(exam_id) if exam_id else None,
            "title": title.strip(),
            "description": description.strip() if description else None,
            "duration": dur,
            "difficulty": diff,
            "priority": prio,
            "prior_knowledge": know,
            "importance": weight
        }

        if deadline:
            sql += ", deadline = :deadline"
            params["deadline"] = deadline

        if confidence_rating is not None:
            try:
                conf = max(0, min(5, int(confidence_rating)))
                sql += ", confidence_rating = :confidence"
                params["confidence"] = conf
            except (ValueError, TypeError):
                pass

        sql += " WHERE id = :id AND user_id = :user_id"
        return execute(sql, params)

    @staticmethod
    def update_status(task_id, user_id, task_status):
        """Update task progress status (PENDING, IN_PROGRESS, COMPLETED)."""
        status_clean = str(task_status).upper()
        if status_clean not in Task.STATUS_CHOICES:
            status_clean = "PENDING"

        sql = """
            UPDATE tasks
            SET task_status = :task_status,
                completed_at = CASE 
                    WHEN :task_status = 'COMPLETED' THEN CURRENT_TIMESTAMP 
                    ELSE NULL 
                END,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {
            "id": task_id,
            "user_id": user_id,
            "task_status": status_clean
        })

    @staticmethod
    def update_confidence(task_id, user_id, confidence_rating):
        """Update student self-confidence rating (1 to 5 stars)."""
        try:
            rating = max(1, min(5, int(confidence_rating)))
        except (ValueError, TypeError):
            rating = 3

        sql = """
            UPDATE tasks
            SET confidence_rating = :rating,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {
            "id": task_id,
            "user_id": user_id,
            "rating": rating
        })

    @staticmethod
    def mark_completed(task_id, user_id, actual_duration_minutes=None, confidence_rating=None):
        """Mark task as COMPLETED, optionally recording actual duration and self-confidence rating."""
        sql = """
            UPDATE tasks 
            SET task_status = 'COMPLETED',
                completed_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
        """
        params = {"id": task_id, "user_id": user_id}
        if actual_duration_minutes is not None:
            sql += ", actual_duration_minutes = :actual_duration"
            params["actual_duration"] = actual_duration_minutes
        if confidence_rating is not None:
            sql += ", confidence_rating = :confidence"
            params["confidence"] = confidence_rating

        sql += " WHERE id = :id AND user_id = :user_id"
        return execute(sql, params)

    @staticmethod
    def record_revision(task_id, user_id):
        """Increment revision count for spaced repetition tracking."""
        sql = """
            UPDATE tasks
            SET revision_count = revision_count + 1, updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {"id": task_id, "user_id": user_id})

    @staticmethod
    def delete(task_id, user_id):
        """Delete a task strictly scoped to the student."""
        return execute(
            "DELETE FROM tasks WHERE id = :id AND user_id = :user_id",
            {"id": task_id, "user_id": user_id}
        )

    @staticmethod
    def get_summary_stats(user_id, subject_id=None):
        """
        Compute aggregate syllabus topic stats for a student:
        Total, Completed, In Progress, Pending, Hard Topics count, and Average Confidence.
        """
        sql = """
            SELECT 
                COUNT(*) AS total_tasks,
                SUM(CASE WHEN task_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_tasks,
                SUM(CASE WHEN task_status = 'IN_PROGRESS' THEN 1 ELSE 0 END) AS in_progress_tasks,
                SUM(CASE WHEN task_status = 'PENDING' THEN 1 ELSE 0 END) AS pending_tasks,
                SUM(CASE WHEN difficulty = 'HARD' THEN 1 ELSE 0 END) AS hard_topics_count,
                AVG(CASE WHEN confidence_rating > 0 THEN confidence_rating ELSE NULL END) AS avg_confidence,
                SUM(CASE WHEN task_status != 'COMPLETED' AND datetime('now') > deadline THEN 1 ELSE 0 END) AS overdue_count
            FROM tasks
            WHERE user_id = :user_id AND status = 1
        """
        params = {"user_id": user_id}
        if subject_id:
            sql += " AND subject_id = :subject_id"
            params["subject_id"] = int(subject_id)

        stats = query_one(sql, params)
        total = stats["total_tasks"] if stats and stats["total_tasks"] else 0
        completed = stats["completed_tasks"] if stats and stats["completed_tasks"] else 0
        rate = round((completed / total * 100), 1) if total > 0 else 0.0
        avg_conf = round(float(stats["avg_confidence"] or 0.0), 1) if stats and stats["avg_confidence"] else 0.0

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "in_progress_tasks": stats["in_progress_tasks"] if stats and stats["in_progress_tasks"] else 0,
            "pending_tasks": stats["pending_tasks"] if stats and stats["pending_tasks"] else 0,
            "hard_topics_count": stats["hard_topics_count"] if stats and stats["hard_topics_count"] else 0,
            "overdue_count": stats["overdue_count"] if stats and stats["overdue_count"] else 0,
            "avg_confidence": avg_conf,
            "completion_rate": rate
        }
