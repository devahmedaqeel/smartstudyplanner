"""
AppTimetableController
----------------------
Handles the 7-day Weekly Visual Timetable / Study Schedule Grid.
Maps scheduled and logged study sessions into visual Morning, Afternoon,
Evening, and Night blocks across Monday to Sunday.
"""

from datetime import datetime, timedelta
from flask import render_template, request, g
from core import query
from app.models.subject import Subject
from app.models.task import Task


class AppTimetableController:
    """Controller for visual 7-day weekly schedule grid."""

    TIMESLOT_BANDS = [
        {"id": "MORNING", "label": "Morning", "time_range": "08:00 - 12:00", "icon": "bi-sunrise", "start_h": 8, "end_h": 12},
        {"id": "AFTERNOON", "label": "Afternoon", "time_range": "12:00 - 17:00", "icon": "bi-sun", "start_h": 12, "end_h": 17},
        {"id": "EVENING", "label": "Evening", "time_range": "17:00 - 21:00", "icon": "bi-sunset", "start_h": 17, "end_h": 21},
        {"id": "NIGHT", "label": "Night", "time_range": "21:00 - 00:00", "icon": "bi-moon-stars", "start_h": 21, "end_h": 24},
    ]

    @staticmethod
    def index():
        """Compute weekly schedule matrix and render grid."""
        student_id = g.current_student["id"]

        # Week offset navigation (0 = current week, -1 = last week, +1 = next week)
        week_offset = request.args.get("week", 0, type=int)

        now = datetime.now()
        # Find Monday of target week
        current_monday = (now - timedelta(days=now.weekday())) + timedelta(weeks=week_offset)
        monday_start = current_monday.replace(hour=0, minute=0, second=0, microsecond=0)
        sunday_end = (monday_start + timedelta(days=6)).replace(hour=23, minute=59, second=59)

        # Build 7 days array
        week_days = []
        for i in range(7):
            d = monday_start + timedelta(days=i)
            is_today = (d.date() == now.date())
            week_days.append({
                "date_str": d.strftime("%Y-%m-%d"),
                "day_name": d.strftime("%A"),
                "short_name": d.strftime("%a"),
                "formatted": d.strftime("%b %d"),
                "is_today": is_today
            })

        # Fetch all sessions in this week window
        sessions = query("""
            SELECT ss.*,
                   s.name as subject_name, s.code as subject_code, s.color_accent,
                   t.title as task_title
            FROM study_sessions ss
            JOIN subjects s ON ss.subject_id = s.id
            LEFT JOIN tasks t ON ss.task_id = t.id
            WHERE ss.user_id = :uid AND ss.status = 1
              AND ss.start_time >= :wstart AND ss.start_time <= :wend
            ORDER BY ss.start_time ASC
        """, {
            "uid": student_id,
            "wstart": monday_start.strftime("%Y-%m-%d 00:00:00"),
            "wend": sunday_end.strftime("%Y-%m-%d 23:59:59")
        })

        # Matrix: grid[day_str][timeslot_id] = list of sessions
        grid = {}
        for wd in week_days:
            grid[wd["date_str"]] = {ts["id"]: [] for ts in AppTimetableController.TIMESLOT_BANDS}

        total_week_minutes = 0
        completed_week_minutes = 0

        for s in sessions:
            st = s.get("start_time")
            if not st:
                continue
            day_key = str(st)[:10]
            try:
                hour = int(str(st)[11:13])
            except Exception:
                hour = 12

            if 8 <= hour < 12:
                band_id = "MORNING"
            elif 12 <= hour < 17:
                band_id = "AFTERNOON"
            elif 17 <= hour < 21:
                band_id = "EVENING"
            else:
                band_id = "NIGHT"

            dur = s.get("duration_minutes") or 45
            total_week_minutes += dur
            if s.get("session_status") == "COMPLETED":
                completed_week_minutes += s.get("actual_duration_minutes") or dur

            if day_key in grid and band_id in grid[day_key]:
                grid[day_key][band_id].append(s)

        subjects = Subject.get_by_user(student_id, status=1)
        tasks = Task.get_by_user(student_id, status=1)

        return render_template(
            "app/timetable/index.html",
            week_days=week_days,
            timeslots=AppTimetableController.TIMESLOT_BANDS,
            grid=grid,
            week_offset=week_offset,
            monday_formatted=monday_start.strftime("%b %d, %Y"),
            sunday_formatted=sunday_end.strftime("%b %d, %Y"),
            total_week_hours=round(total_week_minutes / 60.0, 1),
            completed_week_hours=round(completed_week_minutes / 60.0, 1),
            total_sessions_count=len(sessions),
            subjects=subjects,
            tasks=tasks
        )

