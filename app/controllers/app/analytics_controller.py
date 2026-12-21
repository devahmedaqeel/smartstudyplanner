"""
AppAnalyticsController
----------------------
Handles Visual Productivity Analytics and Performance Reporting.
Aggregates time-series study data, subject distribution, and focus ratings
for rendering via local offline Chart.js.
"""

from datetime import datetime, timedelta
from flask import render_template, g
from core import query, query_one
from app.models.subject import Subject
from app.models.study_session import StudySession


class AppAnalyticsController:
    """Controller for visual productivity and study habit analytics."""

    @staticmethod
    def index():
        """Compute analytics metrics and render visual dashboard."""
        student_id = g.current_student["id"]
        student = g.current_student

        # 1. Subject Study Hours Distribution (for Donut Chart)
        subject_hours = query("""
            SELECT s.id, s.name, s.code, s.color_accent,
                   ROUND(COALESCE(SUM(ss.actual_duration_minutes), 0) / 60.0, 1) as logged_hours
            FROM subjects s
            LEFT JOIN study_sessions ss ON s.id = ss.subject_id AND ss.user_id = :uid AND ss.session_status = 'COMPLETED' AND ss.status = 1
            WHERE s.user_id = :uid AND s.status = 1
            GROUP BY s.id, s.name, s.code, s.color_accent
            ORDER BY logged_hours DESC
        """, {"uid": student_id})

        subj_labels = [f"{s['code']} ({s['name'][:18]})" for s in subject_hours]
        subj_data = [s["logged_hours"] for s in subject_hours]
        subj_colors = [s.get("color_accent") or "#4e73df" for s in subject_hours]

        # 2. Past 7 Days Planned vs Actual Study Hours (for Bar Chart)
        now = datetime.now()
        day_labels = []
        actual_hours_list = []
        planned_hours_list = []
        pref_hours = float(student.get("preferred_daily_hours") or 3.0)

        for i in range(6, -1, -1):
            target_date = now - timedelta(days=i)
            d_str = target_date.strftime("%Y-%m-%d")
            d_name = target_date.strftime("%a (%b %d)")
            day_labels.append(d_name)

            day_stats = query_one("""
                SELECT
                    ROUND(COALESCE(SUM(CASE WHEN session_status = 'COMPLETED' THEN actual_duration_minutes ELSE 0 END), 0) / 60.0, 1) as actual_h,
                    ROUND(COALESCE(SUM(duration_minutes), 0) / 60.0, 1) as planned_h
                FROM study_sessions
                WHERE user_id = :uid AND status = 1
                  AND (date(start_time) = :dt OR substr(start_time, 1, 10) = :dt)
            """, {"uid": student_id, "dt": d_str})

            act = day_stats["actual_h"] if day_stats else 0.0
            plan = day_stats["planned_h"] if day_stats and day_stats["planned_h"] > 0 else pref_hours

            actual_hours_list.append(act)
            planned_hours_list.append(plan)

        # 3. Focus Quality Distribution (1 to 5 Stars)
        focus_counts = query("""
            SELECT focus_rating, COUNT(*) as cnt
            FROM study_sessions
            WHERE user_id = :uid AND session_status = 'COMPLETED' AND status = 1 AND focus_rating IS NOT NULL
            GROUP BY focus_rating
            ORDER BY focus_rating ASC
        """, {"uid": student_id})

        focus_map = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for fc in focus_counts:
            r = fc.get("focus_rating")
            if r in focus_map:
                focus_map[r] = fc.get("cnt", 0)

        focus_labels = ["1★ Distracted", "2★ Low Focus", "3★ Moderate", "4★ Good Flow", "5★ Deep Focus"]
        focus_data = [focus_map[1], focus_map[2], focus_map[3], focus_map[4], focus_map[5]]

        # 4. Summary Overall Stats
        summary = StudySession.get_summary_stats(student_id)
        streak = StudySession.get_study_streak(student_id)

        return render_template(
            "app/analytics/index.html",
            summary=summary,
            streak=streak,
            subj_labels=subj_labels,
            subj_data=subj_data,
            subj_colors=subj_colors,
            day_labels=day_labels,
            actual_hours_list=actual_hours_list,
            planned_hours_list=planned_hours_list,
            focus_labels=focus_labels,
            focus_data=focus_data,
            subject_hours=subject_hours
        )

