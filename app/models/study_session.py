"""
StudySession Model
------------------
Handles calendar study blocks, post-session reflection logging,
focus & distraction tracking, and automated detection of missed sessions
using raw SQL queries.
"""

from datetime import datetime, timedelta
from core import query, query_one, execute


class StudySession:
    """StudySession Model - Direct Raw SQL Operations."""

    # Domain constants
    SESSION_STATUSES = ["SCHEDULED", "IN_PROGRESS", "COMPLETED", "MISSED", "RESCHEDULED"]
    DISTRACTION_LEVELS = ["NONE", "LOW", "MEDIUM", "HIGH"]
    ENERGY_LEVELS = ["LOW", "MEDIUM", "HIGH"]

    SESSION_STATUS_MAP = {
        "SCHEDULED": {"label": "Scheduled", "badge": "bg-primary", "icon": "bi-calendar-event"},
        "IN_PROGRESS": {"label": "In Progress", "badge": "bg-info text-dark", "icon": "bi-play-circle"},
        "COMPLETED": {"label": "Completed", "badge": "bg-success", "icon": "bi-check-circle-fill"},
        "MISSED": {"label": "Missed", "badge": "bg-danger", "icon": "bi-exclamation-triangle-fill"},
        "RESCHEDULED": {"label": "Rescheduled", "badge": "bg-warning text-dark", "icon": "bi-arrow-repeat"},
    }

    DISTRACTION_MAP = {
        "NONE": {"label": "Zero Distractions", "badge": "bg-success text-white"},
        "LOW": {"label": "Low", "badge": "bg-info text-dark"},
        "MEDIUM": {"label": "Moderate", "badge": "bg-warning text-dark"},
        "HIGH": {"label": "High", "badge": "bg-danger text-white"},
    }

    ENERGY_MAP = {
        "LOW": {"label": "Low Energy", "badge": "bg-secondary text-white", "icon": "bi-battery"},
        "MEDIUM": {"label": "Medium Energy", "badge": "bg-primary text-white", "icon": "bi-battery-half"},
        "HIGH": {"label": "Peak Energy", "badge": "bg-success text-white", "icon": "bi-battery-full"},
    }

    @staticmethod
    def get_by_user(user_id, date_from=None, date_to=None, session_status=None, subject_id=None, limit=None):
        """
        Fetch study sessions for a student with joined subject and task details.
        Supports filtering by date range, status, and subject.
        """
        sql = """
            SELECT ss.*,
                   s.name AS subject_name,
                   s.code AS subject_code,
                   s.color_accent,
                   t.title AS task_title,
                   t.difficulty AS task_difficulty
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            LEFT JOIN tasks t ON ss.task_id = t.id
            WHERE ss.user_id = :user_id AND ss.status = 1
        """
        params = {"user_id": user_id}

        if session_status and session_status != "ALL":
            sql += " AND ss.session_status = :session_status"
            params["session_status"] = session_status

        if subject_id:
            sql += " AND ss.subject_id = :subject_id"
            params["subject_id"] = subject_id

        if date_from:
            sql += " AND date(ss.start_time) >= date(:date_from)"
            params["date_from"] = date_from

        if date_to:
            sql += " AND date(ss.start_time) <= date(:date_to)"
            params["date_to"] = date_to

        sql += " ORDER BY ss.start_time DESC"

        if limit:
            sql += f" LIMIT {int(limit)}"

        sessions = query(sql, params)
        for s in sessions:
            s["status_meta"] = StudySession.SESSION_STATUS_MAP.get(
                s.get("session_status", "SCHEDULED"),
                {"label": s.get("session_status"), "badge": "bg-secondary", "icon": "bi-calendar"}
            )
            s["distraction_meta"] = StudySession.DISTRACTION_MAP.get(
                s.get("distraction_level", "LOW"),
                {"label": "Low", "badge": "bg-info text-dark"}
            )
            s["energy_meta"] = StudySession.ENERGY_MAP.get(
                s.get("energy_level", "MEDIUM"),
                {"label": "Medium", "badge": "bg-primary", "icon": "bi-battery-half"}
            )
        return sessions

    @staticmethod
    def get_upcoming(user_id, limit=10):
        """Fetch scheduled upcoming or today's study blocks."""
        sql = """
            SELECT ss.*,
                   s.name AS subject_name,
                   s.code AS subject_code,
                   s.color_accent,
                   t.title AS task_title,
                   t.difficulty AS task_difficulty
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            LEFT JOIN tasks t ON ss.task_id = t.id
            WHERE ss.user_id = :user_id
              AND ss.status = 1
              AND ss.session_status = 'SCHEDULED'
            ORDER BY ss.start_time ASC
        """
        if limit:
            sql += f" LIMIT {int(limit)}"

        sessions = query(sql, {"user_id": user_id})
        for s in sessions:
            s["status_meta"] = StudySession.SESSION_STATUS_MAP.get("SCHEDULED")
        return sessions

    @staticmethod
    def find_by_id(session_id, user_id=None):
        """Find a session by ID with joined course and topic details."""
        sql = """
            SELECT ss.*,
                   s.name AS subject_name,
                   s.code AS subject_code,
                   s.color_accent,
                   t.title AS task_title,
                   t.difficulty AS task_difficulty,
                   t.confidence_rating AS task_confidence
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            LEFT JOIN tasks t ON ss.task_id = t.id
            WHERE ss.id = :id AND ss.status = 1
        """
        params = {"id": session_id}
        if user_id:
            sql += " AND ss.user_id = :user_id"
            params["user_id"] = user_id

        res = query_one(sql, params)
        if res:
            res["status_meta"] = StudySession.SESSION_STATUS_MAP.get(
                res.get("session_status", "SCHEDULED"),
                {"label": res.get("session_status"), "badge": "bg-secondary", "icon": "bi-calendar"}
            )
            res["distraction_meta"] = StudySession.DISTRACTION_MAP.get(
                res.get("distraction_level", "LOW"),
                {"label": "Low", "badge": "bg-info text-dark"}
            )
            res["energy_meta"] = StudySession.ENERGY_MAP.get(
                res.get("energy_level", "MEDIUM"),
                {"label": "Medium", "badge": "bg-primary", "icon": "bi-battery-half"}
            )
        return res

    @staticmethod
    def schedule(user_id, subject_id, title, start_time, end_time, duration_minutes=45, task_id=None, notes=None):
        """Schedule a future study block."""
        sql = """
            INSERT INTO study_sessions (
                user_id, subject_id, task_id, title,
                start_time, end_time, duration_minutes,
                actual_duration_minutes, session_status,
                focus_rating, distraction_level, energy_level,
                notes, status
            )
            VALUES (
                :user_id, :subject_id, :task_id, :title,
                :start_time, :end_time, :duration,
                0, 'SCHEDULED',
                3, 'LOW', 'MEDIUM',
                :notes, 1
            )
        """
        return execute(sql, {
            "user_id": user_id,
            "subject_id": subject_id,
            "task_id": task_id,
            "title": title.strip() if title else "Study Session",
            "start_time": start_time,
            "end_time": end_time,
            "duration": int(duration_minutes) if duration_minutes else 45,
            "notes": notes.strip() if notes else None
        })

    @staticmethod
    def quick_log(user_id, subject_id, title, actual_duration_minutes, focus_rating=3, distraction_level="LOW", energy_level="MEDIUM", task_id=None, notes=None, session_time=None):
        """Directly log a completed spontaneous study session."""
        if not session_time:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            now_str = session_time

        sql = """
            INSERT INTO study_sessions (
                user_id, subject_id, task_id, title,
                start_time, end_time, duration_minutes,
                actual_duration_minutes, session_status,
                focus_rating, distraction_level, energy_level,
                notes, status
            )
            VALUES (
                :user_id, :subject_id, :task_id, :title,
                :start_time, :end_time, :duration,
                :actual_duration, 'COMPLETED',
                :focus, :distraction, :energy,
                :notes, 1
            )
        """
        dur = int(actual_duration_minutes) if actual_duration_minutes else 45
        return execute(sql, {
            "user_id": user_id,
            "subject_id": subject_id,
            "task_id": task_id,
            "title": title.strip() if title else "Quick Study Log",
            "start_time": now_str,
            "end_time": now_str,
            "duration": dur,
            "actual_duration": dur,
            "focus": max(1, min(5, int(focus_rating))),
            "distraction": distraction_level if distraction_level in StudySession.DISTRACTION_LEVELS else "LOW",
            "energy": energy_level if energy_level in StudySession.ENERGY_LEVELS else "MEDIUM",
            "notes": notes.strip() if notes else None
        })

    @staticmethod
    def log_completion(session_id, user_id, actual_duration_minutes, focus_rating=3, distraction_level="LOW", energy_level="MEDIUM", notes=None):
        """Complete a scheduled study block with reflection metrics."""
        sql = """
            UPDATE study_sessions
            SET session_status = 'COMPLETED',
                actual_duration_minutes = :actual_duration,
                focus_rating = :focus,
                distraction_level = :distraction,
                energy_level = :energy,
                notes = CASE WHEN :notes IS NOT NULL AND :notes != '' THEN :notes ELSE notes END,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id AND status = 1
        """
        params = {
            "id": session_id,
            "user_id": user_id,
            "actual_duration": int(actual_duration_minutes) if actual_duration_minutes else 45,
            "focus": max(1, min(5, int(focus_rating))),
            "distraction": distraction_level if distraction_level in StudySession.DISTRACTION_LEVELS else "LOW",
            "energy": energy_level if energy_level in StudySession.ENERGY_LEVELS else "MEDIUM",
            "notes": notes.strip() if notes else None
        }
        return execute(sql, params)

    @staticmethod
    def mark_missed(session_id, user_id, notes=None):
        """Explicitly flag a scheduled study block as missed."""
        sql = """
            UPDATE study_sessions
            SET session_status = 'MISSED',
                notes = CASE WHEN :notes IS NOT NULL AND :notes != '' THEN :notes ELSE notes END,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id AND status = 1
        """
        return execute(sql, {
            "id": session_id,
            "user_id": user_id,
            "notes": notes.strip() if notes else None
        })

    @staticmethod
    def auto_detect_missed(user_id):
        """
        Detect past scheduled study blocks whose end_time has passed
        without being logged, and automatically transition them to 'MISSED'.
        Critical for the AI Risk Radar's consistency and velocity penalty calculation.
        """
        sql = """
            UPDATE study_sessions
            SET session_status = 'MISSED',
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = :user_id
              AND status = 1
              AND session_status = 'SCHEDULED'
              AND datetime(end_time) < datetime('now', 'localtime')
        """
        return execute(sql, {"user_id": user_id})

    @staticmethod
    def update(session_id, user_id, title, subject_id, task_id, start_time, end_time, duration_minutes, notes=None):
        """Update scheduled study block parameters."""
        sql = """
            UPDATE study_sessions
            SET title = :title,
                subject_id = :subject_id,
                task_id = :task_id,
                start_time = :start_time,
                end_time = :end_time,
                duration_minutes = :duration,
                notes = :notes,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = :id AND user_id = :user_id AND status = 1
        """
        return execute(sql, {
            "id": session_id,
            "user_id": user_id,
            "title": title.strip() if title else "Study Session",
            "subject_id": subject_id,
            "task_id": task_id,
            "start_time": start_time,
            "end_time": end_time,
            "duration": int(duration_minutes) if duration_minutes else 45,
            "notes": notes.strip() if notes else None
        })

    @staticmethod
    def delete(session_id, user_id):
        """Delete a study session strictly scoped to the student."""
        return execute(
            "DELETE FROM study_sessions WHERE id = :id AND user_id = :user_id",
            {"id": session_id, "user_id": user_id}
        )

    @staticmethod
    def get_summary_stats(user_id):
        """
        Calculate aggregate study session statistics for student dashboard & AI Radar:
        - Total hours logged (lifetime & past 7 days)
        - Scheduled, completed, missed counts
        - Completion rate %
        - Average focus rating (1-5)
        """
        # Overall counts
        counts_res = query_one("""
            SELECT
                COUNT(*) AS total_sessions,
                SUM(CASE WHEN session_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_count,
                SUM(CASE WHEN session_status = 'SCHEDULED' THEN 1 ELSE 0 END) AS scheduled_count,
                SUM(CASE WHEN session_status = 'MISSED' THEN 1 ELSE 0 END) AS missed_count,
                SUM(CASE WHEN session_status = 'COMPLETED' THEN actual_duration_minutes ELSE 0 END) AS total_logged_minutes,
                AVG(CASE WHEN session_status = 'COMPLETED' THEN focus_rating ELSE NULL END) AS avg_focus
            FROM study_sessions
            WHERE user_id = :user_id AND status = 1
        """, {"user_id": user_id})

        # Past 7 days logged minutes
        week_res = query_one("""
            SELECT SUM(actual_duration_minutes) AS week_logged_minutes
            FROM study_sessions
            WHERE user_id = :user_id
              AND status = 1
              AND session_status = 'COMPLETED'
              AND datetime(start_time) >= datetime('now', '-7 days', 'localtime')
        """, {"user_id": user_id})

        total_sessions = counts_res["total_sessions"] if counts_res and counts_res["total_sessions"] else 0
        completed_count = counts_res["completed_count"] if counts_res and counts_res["completed_count"] else 0
        scheduled_count = counts_res["scheduled_count"] if counts_res and counts_res["scheduled_count"] else 0
        missed_count = counts_res["missed_count"] if counts_res and counts_res["missed_count"] else 0
        total_logged_minutes = counts_res["total_logged_minutes"] if counts_res and counts_res["total_logged_minutes"] else 0
        week_logged_minutes = week_res["week_logged_minutes"] if week_res and week_res["week_logged_minutes"] else 0
        avg_focus = counts_res["avg_focus"] if counts_res and counts_res["avg_focus"] else 0.0

        # Completion rate considers finalized sessions (completed vs missed)
        decided_sessions = completed_count + missed_count
        completion_rate = round((completed_count / decided_sessions) * 100, 1) if decided_sessions > 0 else 100.0

        return {
            "total_sessions": total_sessions,
            "completed_count": completed_count,
            "scheduled_count": scheduled_count,
            "missed_count": missed_count,
            "total_logged_hours": round(total_logged_minutes / 60.0, 1),
            "week_logged_hours": round(week_logged_minutes / 60.0, 1),
            "completion_rate": completion_rate,
            "avg_focus": round(float(avg_focus), 1) if avg_focus else 0.0,
        }

    @staticmethod
    def get_study_streak(user_id):
        """
        Calculate current consecutive daily study streak and milestone gamification badges.
        Counts backwards from today (or yesterday if today's study block hasn't been logged yet).
        """
        dates_res = query("""
            SELECT DISTINCT substr(start_time, 1, 10) AS study_date
            FROM study_sessions
            WHERE user_id = :user_id
              AND session_status = 'COMPLETED'
              AND status = 1
            ORDER BY study_date DESC
        """, {"user_id": user_id})

        if not dates_res:
            return {
                "streak_days": 0,
                "badge": "Streak Starter",
                "badge_class": "bg-secondary-subtle text-secondary border border-secondary-subtle",
                "icon": "bi-sparkles",
                "studied_today": False,
                "next_milestone": 3
            }

        logged_dates = {row["study_date"] for row in dates_res}
        now = datetime.now()
        today_str = now.strftime("%Y-%m-%d")
        yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")

        studied_today = today_str in logged_dates

        # If student completed a block today, start count from today;
        # otherwise if they studied yesterday, the streak is alive from yesterday!
        if studied_today:
            current_check = now
        elif yesterday_str in logged_dates:
            current_check = now - timedelta(days=1)
        else:
            return {
                "streak_days": 0,
                "badge": "Ready to Start",
                "badge_class": "bg-secondary-subtle text-secondary border border-secondary-subtle",
                "icon": "bi-cup-hot",
                "studied_today": False,
                "next_milestone": 3
            }

        streak = 0
        while True:
            date_key = current_check.strftime("%Y-%m-%d")
            if date_key in logged_dates:
                streak += 1
                current_check -= timedelta(days=1)
            else:
                break

        # Gamification Tier & Milestone
        if streak >= 14:
            badge = "Unstoppable Scholar"
            badge_class = "bg-warning-subtle text-warning-emphasis border border-warning-subtle"
            icon = "bi-trophy-fill text-warning"
            next_milestone = 30
        elif streak >= 7:
            badge = "Master of Focus"
            badge_class = "bg-primary-subtle text-primary border border-primary-subtle"
            icon = "bi-award-fill text-primary"
            next_milestone = 14
        elif streak >= 3:
            badge = "Consistent Learner"
            badge_class = "bg-danger-subtle text-danger border border-danger-subtle"
            icon = "bi-fire text-danger"
            next_milestone = 7
        else:
            badge = "Streak Starter"
            badge_class = "bg-info-subtle text-info-emphasis border border-info-subtle"
            icon = "bi-lightning-charge-fill text-info"
            next_milestone = 3

        return {
            "streak_days": streak,
            "badge": badge,
            "badge_class": badge_class,
            "icon": icon,
            "studied_today": studied_today,
            "next_milestone": next_milestone
        }

    @staticmethod
    def get_burnout_risk(user_id):
        """
        Evaluate cognitive workload and mental fatigue against the student's daily capacity limits.
        Detects overload triggers (exceeding max_daily_capacity_hours, fatigue clusters).
        """
        from app.models.user import User

        user = User.find_by_id(user_id) or {}
        max_daily_capacity = float(user.get("max_daily_capacity_hours") or 6.0)
        preferred_daily = float(user.get("preferred_daily_hours") or 3.0)

        # Query today's logged actual minutes and energy distribution
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_res = query_one("""
            SELECT
                COUNT(*) as session_count,
                COALESCE(SUM(actual_duration_minutes), 0) as logged_minutes,
                SUM(CASE WHEN energy_level = 'LOW' THEN 1 ELSE 0 END) as low_energy_count,
                AVG(focus_rating) as avg_focus
            FROM study_sessions
            WHERE user_id = :uid AND status = 1 AND session_status = 'COMPLETED'
              AND (date(start_time) = :today OR substr(start_time, 1, 10) = :today)
        """, {"uid": user_id, "today": today_str})

        logged_minutes = today_res["logged_minutes"] if today_res else 0
        logged_hours = round(logged_minutes / 60.0, 1)
        low_energy_count = today_res["low_energy_count"] if today_res and today_res["low_energy_count"] else 0
        session_count = today_res["session_count"] if today_res and today_res["session_count"] else 0

        capacity_utilization_pct = min(100.0, round((logged_hours / max_daily_capacity) * 100.0, 1)) if max_daily_capacity > 0 else 0.0

        if logged_hours >= max_daily_capacity:
            level = "CRITICAL"
            badge = "bg-danger text-white"
            icon = "bi-exclamation-octagon-fill text-danger"
            advice = (
                f"Burnout Warning: You have logged {logged_hours}h today, reaching your maximum limit ({max_daily_capacity}h). "
                "Conclude your study blocks for today and sleep early to preserve cognitive consolidation."
            )
        elif logged_hours >= (0.80 * max_daily_capacity) or (session_count >= 3 and low_energy_count >= 2):
            level = "FATIGUE"
            badge = "bg-warning text-dark"
            icon = "bi-exclamation-triangle-fill text-warning"
            advice = (
                f"Cognitive Load High: You have studied {logged_hours}h of deep focus today. "
                "Take a mandatory 30-minute break away from screens before starting another block."
            )
        elif logged_hours >= preferred_daily:
            level = "TARGET REACHED"
            badge = "bg-success text-white"
            icon = "bi-check-circle-fill text-success"
            advice = (
                f"Daily Goal Achieved: You reached your {preferred_daily}h target ({logged_hours}h logged). "
                "Any additional studying should be light review."
            )
        else:
            level = "OPTIMAL"
            badge = "bg-info text-dark"
            icon = "bi-battery-charging text-primary"
            advice = (
                f"Sustainable Pace: {logged_hours}h logged of {preferred_daily}h target. "
                "Your cognitive reserves are fresh and optimal."
            )

        return {
            "level": level,
            "badge": badge,
            "icon": icon,
            "advice": advice,
            "logged_hours": logged_hours,
            "max_daily_capacity": max_daily_capacity,
            "preferred_daily": preferred_daily,
            "capacity_utilization_pct": capacity_utilization_pct
        }
