"""
Notification Model
------------------
Handles student alerts and notifications for upcoming deadlines, missed study sessions,
and high study risk warnings using clean raw SQL queries.
"""

from core import query, query_one, execute
from datetime import datetime


class Notification:
    """Notification Model - Direct Raw SQL Operations."""

    NOTIFICATION_TYPES = ["radar_risk", "missed_session", "exam_deadline", "task_overdue", "deadline"]

    TYPE_META = {
        "radar_risk": {
            "label": "AI Risk Warning",
            "badge": "bg-danger text-white",
            "text": "text-danger",
            "icon": "bi-shield-slash-fill",
            "border": "border-danger",
            "bg_subtle": "bg-danger-subtle"
        },
        "missed_session": {
            "label": "Missed Study Block",
            "badge": "bg-warning text-dark",
            "text": "text-warning",
            "icon": "bi-exclamation-triangle-fill",
            "border": "border-warning",
            "bg_subtle": "bg-warning-subtle"
        },
        "exam_deadline": {
            "label": "Upcoming Exam",
            "badge": "bg-primary text-white",
            "text": "text-primary",
            "icon": "bi-calendar-event-fill",
            "border": "border-primary",
            "bg_subtle": "bg-primary-subtle"
        },
        "task_overdue": {
            "label": "Overdue Topic",
            "badge": "bg-secondary text-white",
            "text": "text-secondary",
            "icon": "bi-journal-x",
            "border": "border-secondary",
            "bg_subtle": "bg-secondary-subtle"
        },
        "deadline": {
            "label": "Notice",
            "badge": "bg-info text-dark",
            "text": "text-info",
            "icon": "bi-bell-fill",
            "border": "border-info",
            "bg_subtle": "bg-info-subtle"
        }
    }

    @staticmethod
    def get_by_user(user_id, unread_only=False, notification_type=None, limit=50):
        """Fetch notifications for a student, ordered newest first, enriched with presentation metadata."""
        sql = """
            SELECT * FROM notifications
            WHERE user_id = :user_id AND status = 1
        """
        params = {"user_id": user_id, "limit": limit}
        if unread_only:
            sql += " AND is_read = 0"
        if notification_type and notification_type != "ALL":
            sql += " AND type = :type"
            params["type"] = notification_type

        sql += " ORDER BY created_at DESC LIMIT :limit"
        rows = query(sql, params)
        for r in rows:
            r["meta"] = Notification.TYPE_META.get(r.get("type", "deadline"), Notification.TYPE_META["deadline"])
        return rows

    @staticmethod
    def count_unread(user_id):
        """Count unread notifications for badge counter in UI."""
        row = query_one(
            "SELECT COUNT(*) AS total FROM notifications WHERE user_id = :user_id AND is_read = 0 AND status = 1",
            {"user_id": user_id}
        )
        return row["total"] if row else 0

    @staticmethod
    def find_by_id(notification_id, user_id=None):
        """Find a single notification by ID."""
        sql = "SELECT * FROM notifications WHERE id = :id AND status = 1"
        params = {"id": notification_id}
        if user_id:
            sql += " AND user_id = :user_id"
            params["user_id"] = user_id
        res = query_one(sql, params)
        if res:
            res["meta"] = Notification.TYPE_META.get(res.get("type", "deadline"), Notification.TYPE_META["deadline"])
        return res

    @staticmethod
    def create(user_id, title, message, notification_type="deadline", link=None):
        """Create a new notification/alert for a user."""
        sql = """
            INSERT INTO notifications (user_id, title, message, type, is_read, link, status)
            VALUES (:user_id, :title, :message, :type, 0, :link, 1)
        """
        return execute(sql, {
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": notification_type,
            "link": link
        })

    @staticmethod
    def mark_as_read(notification_id, user_id):
        """Mark a specific notification as read."""
        sql = """
            UPDATE notifications
            SET is_read = 1, updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id
        """
        return execute(sql, {"id": notification_id, "user_id": user_id})

    @staticmethod
    def mark_all_read(user_id):
        """Mark all notifications as read for a user."""
        sql = """
            UPDATE notifications
            SET is_read = 1, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = :user_id AND is_read = 0
        """
        return execute(sql, {"user_id": user_id})

    @staticmethod
    def delete(notification_id, user_id):
        """Delete a notification."""
        return execute(
            "DELETE FROM notifications WHERE id = :id AND user_id = :user_id",
            {"id": notification_id, "user_id": user_id}
        )

    @staticmethod
    def clear_all(user_id):
        """Delete all notifications for a student."""
        return execute(
            "DELETE FROM notifications WHERE user_id = :user_id",
            {"user_id": user_id}
        )

    @staticmethod
    def generate_system_alerts(user_id):
        """
        Proactively evaluates academic state to create early warning notifications.
        Includes de-duplication to prevent repeated alerts for the same condition.
        """
        # 1. Missed Study Sessions
        # Auto-detect any newly elapsed sessions first
        execute("""
            UPDATE study_sessions
            SET session_status = 'MISSED', updated_at = CURRENT_TIMESTAMP
            WHERE user_id = :uid
              AND session_status = 'SCHEDULED'
              AND datetime(start_time) < datetime('now', 'localtime')
              AND status = 1
        """, {"uid": user_id})

        missed = query("""
            SELECT ss.id, ss.title, s.code, ss.start_time
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            WHERE ss.user_id = :uid
              AND ss.session_status = 'MISSED'
              AND ss.status = 1
              AND date(ss.start_time) >= date('now', '-7 days')
            ORDER BY ss.start_time DESC
            LIMIT 3
        """, {"uid": user_id})

        for ms in missed:
            link_target = f"/app/sessions/edit/{ms['id']}"
            existing = query_one("""
                SELECT id FROM notifications
                WHERE user_id = :uid AND type = 'missed_session' AND link = :link
            """, {"uid": user_id, "link": link_target})
            if not existing:
                date_label = ms["start_time"][:10] if ms.get("start_time") else "recently"
                Notification.create(
                    user_id=user_id,
                    title=f"Missed Block: {ms['title']} ({ms['code']})",
                    message=f"Your scheduled study block on {date_label} was missed. Reschedule or log catch-up time to maintain study velocity.",
                    notification_type="missed_session",
                    link=link_target
                )

        # 2. High-Risk Radar Exam Warnings
        high_risks = query("""
            SELECT r.id AS assessment_id, r.readiness_score, r.velocity_deficit_hours,
                   e.id AS exam_id, e.title AS exam_title, s.code AS subject_code
            FROM risk_assessments r
            JOIN exams e ON r.exam_id = e.id
            JOIN subjects s ON e.subject_id = s.id
            WHERE r.user_id = :uid
              AND r.status = 1
              AND r.risk_level = 'HIGH'
              AND datetime(e.exam_date) >= datetime('now', 'localtime')
            ORDER BY r.assessment_date DESC
            LIMIT 3
        """, {"uid": user_id})

        for hr in high_risks:
            link_target = f"/app/radar/assessment/{hr['assessment_id']}"
            existing = query_one("""
                SELECT id FROM notifications
                WHERE user_id = :uid AND type = 'radar_risk' AND link = :link
            """, {"uid": user_id, "link": link_target})
            if not existing:
                Notification.create(
                    user_id=user_id,
                    title=f"High Risk Alert: {hr['exam_title']} ({hr['readiness_score']}%)",
                    message=f"{hr['subject_code']} is at critical risk with a {hr['velocity_deficit_hours']}h velocity deficit. Review AI diagnosis and recovery roadmap.",
                    notification_type="radar_risk",
                    link=link_target
                )

        # 3. Upcoming Exam Deadlines within 3 Days
        upcoming_exams = query("""
            SELECT e.id, e.title, e.exam_date, s.code AS subject_code,
                   CAST((julianday(e.exam_date) - julianday('now', 'localtime')) AS INTEGER) AS days_left
            FROM exams e
            JOIN subjects s ON e.subject_id = s.id
            WHERE e.user_id = :uid
              AND e.status = 1
              AND julianday(e.exam_date) >= julianday('now', 'localtime')
              AND julianday(e.exam_date) <= julianday('now', 'localtime', '+3 days')
            ORDER BY e.exam_date ASC
            LIMIT 3
        """, {"uid": user_id})

        for ue in upcoming_exams:
            link_target = "/app/exams"
            days = max(0, ue.get("days_left", 0))
            existing = query_one("""
                SELECT id FROM notifications
                WHERE user_id = :uid AND type = 'exam_deadline'
                  AND title LIKE :pattern
                  AND date(created_at) >= date('now', 'localtime', '-2 days')
            """, {"uid": user_id, "pattern": f"%{ue['title']}%"})
            if not existing:
                day_str = "today" if days == 0 else (f"in {days} day" if days == 1 else f"in {days} days")
                Notification.create(
                    user_id=user_id,
                    title=f"Exam Milestone: {ue['title']} ({day_str})",
                    message=f"{ue['subject_code']} assessment is scheduled {day_str} ({ue['exam_date'][:10]}). Make sure high-priority syllabus topics are reviewed.",
                    notification_type="exam_deadline",
                    link=link_target
                )

        # 4. Overdue High Priority Syllabus Topics
        overdue_topics = query("""
            SELECT t.id, t.title, s.code AS subject_code, t.deadline
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            WHERE t.user_id = :uid
              AND t.status = 1
              AND t.task_status != 'COMPLETED'
              AND datetime(t.deadline) < datetime('now', 'localtime')
              AND (t.priority = 'HIGH' OR t.difficulty = 'HARD')
            ORDER BY t.deadline ASC
            LIMIT 2
        """, {"uid": user_id})

        for ot in overdue_topics:
            link_target = f"/app/tasks/edit/{ot['id']}"
            existing = query_one("""
                SELECT id FROM notifications
                WHERE user_id = :uid AND type = 'task_overdue' AND link = :link
            """, {"uid": user_id, "link": link_target})
            if not existing:
                Notification.create(
                    user_id=user_id,
                    title=f"Overdue Topic: {ot['title']} ({ot['subject_code']})",
                    message=f"High-priority syllabus topic passed its deadline ({ot['deadline'][:10]}). Update progress or reschedule target date.",
                    notification_type="task_overdue",
                    link=link_target
                )
