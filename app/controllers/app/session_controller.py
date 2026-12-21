"""
AppStudySessionController
-------------------------
Manages student study blocks, calendar agendas, post-study reflections,
cognitive focus tracking, and auto-detection of missed study sessions.
"""

from datetime import datetime, timedelta
from flask import render_template, request, redirect, url_for, flash, g
from app.models.study_session import StudySession
from app.models.subject import Subject
from app.models.task import Task
from app.models.user import User


class AppStudySessionController:
    """Controller handling student study sessions, calendar blocking, and logs."""

    @staticmethod
    def index():
        """
        Dashboard of scheduled agendas and historical study logs.
        Automatically updates missed sessions before rendering.
        """
        student_id = g.current_student["id"]

        # 1. Proactively auto-detect elapsed scheduled sessions
        StudySession.auto_detect_missed(student_id)

        # 2. Extract search and filter parameters
        status_filter = request.args.get("status", "ALL")
        subject_id = request.args.get("subject_id", type=int)
        date_from = request.args.get("date_from", "")
        date_to = request.args.get("date_to", "")

        # 3. Retrieve sessions and metrics
        sessions = StudySession.get_by_user(
            user_id=student_id,
            date_from=date_from or None,
            date_to=date_to or None,
            session_status=status_filter if status_filter in StudySession.SESSION_STATUSES else None,
            subject_id=subject_id,
            limit=50
        )
        upcoming_sessions = StudySession.get_upcoming(student_id, limit=5)
        summary_stats = StudySession.get_summary_stats(student_id)
        streak = StudySession.get_study_streak(student_id)
        subjects = Subject.get_by_user(student_id, status=1)
        student_profile = User.find_by_id(student_id)

        return render_template(
            "app/sessions/index.html",
            sessions=sessions,
            upcoming_sessions=upcoming_sessions,
            summary=summary_stats,
            streak=streak,
            subjects=subjects,
            student_profile=student_profile,
            current_status=status_filter,
            current_subject=subject_id,
            current_date_from=date_from,
            current_date_to=date_to,
            statuses=StudySession.SESSION_STATUSES,
            distraction_levels=StudySession.DISTRACTION_LEVELS,
            energy_levels=StudySession.ENERGY_LEVELS
        )

    @staticmethod
    def create():
        """Form and handler for scheduling upcoming study blocks."""
        student_id = g.current_student["id"]
        subjects = Subject.get_by_user(student_id, status=1)

        if not subjects:
            flash("Please add at least one subject before scheduling a study session.", "warning")
            return redirect(url_for("app.subjects_create"))

        if request.method == "POST":
            subject_id = request.form.get("subject_id", type=int)
            task_id = request.form.get("task_id", type=int)
            title = request.form.get("title", "").strip()
            start_time_str = request.form.get("start_time", "").strip()
            duration_minutes = request.form.get("duration_minutes", type=int) or 45
            notes = request.form.get("notes", "").strip()

            # Validation
            if not subject_id or not Subject.find_by_id(subject_id, student_id):
                flash("Please select a valid subject.", "danger")
                return redirect(url_for("app.sessions_create"))

            if not title:
                # Default to subject name if title is omitted
                sub = Subject.find_by_id(subject_id, student_id)
                title = f"Study Block: {sub['name']}" if sub else "Study Session"

            if not start_time_str:
                flash("Please specify a starting date and time.", "danger")
                return redirect(url_for("app.sessions_create"))

            try:
                # Parse datetime-local string (YYYY-MM-DDTHH:MM) or standard
                clean_start = start_time_str.replace("T", " ")
                if len(clean_start) == 16:
                    start_dt = datetime.strptime(clean_start, "%Y-%m-%d %H:%M")
                else:
                    start_dt = datetime.strptime(clean_start, "%Y-%m-%d %H:%M:%S")
                end_dt = start_dt + timedelta(minutes=duration_minutes)
            except ValueError:
                flash("Invalid date/time format. Please pick a valid datetime.", "danger")
                return redirect(url_for("app.sessions_create"))

            # Optional linked task verification
            if task_id and not Task.find_by_id(task_id, student_id):
                task_id = None

            StudySession.schedule(
                user_id=student_id,
                subject_id=subject_id,
                title=title,
                start_time=start_dt.strftime("%Y-%m-%d %H:%M:%S"),
                end_time=end_dt.strftime("%Y-%m-%d %H:%M:%S"),
                duration_minutes=duration_minutes,
                task_id=task_id,
                notes=notes
            )

            flash("Study block scheduled successfully! Stay disciplined.", "success")
            return redirect(url_for("app.sessions_index"))

        # Pre-selections via query string (e.g. ?subject_id=2&task_id=5)
        pre_subject_id = request.args.get("subject_id", type=int)
        pre_task_id = request.args.get("task_id", type=int)
        tasks = Task.get_by_user(student_id)
        student_profile = User.find_by_id(student_id)

        # Default suggestion: Today with upcoming hour
        suggested_start = (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%dT%H:00")
        default_duration = student_profile.get("session_duration_minutes", 45) if student_profile else 45

        return render_template(
            "app/sessions/create.html",
            subjects=subjects,
            tasks=tasks,
            student_profile=student_profile,
            pre_subject_id=pre_subject_id,
            pre_task_id=pre_task_id,
            suggested_start=suggested_start,
            default_duration=default_duration
        )

    @staticmethod
    def quick_log():
        """Form and handler for immediately recording a spontaneous completed study block."""
        student_id = g.current_student["id"]
        subjects = Subject.get_by_user(student_id, status=1)

        if not subjects:
            flash("Please add at least one subject before logging study sessions.", "warning")
            return redirect(url_for("app.subjects_create"))

        if request.method == "POST":
            subject_id = request.form.get("subject_id", type=int)
            task_id = request.form.get("task_id", type=int)
            title = request.form.get("title", "").strip()
            actual_duration = request.form.get("actual_duration_minutes", type=int) or 45
            focus_rating = request.form.get("focus_rating", type=int) or 3
            distraction_level = request.form.get("distraction_level", "LOW")
            energy_level = request.form.get("energy_level", "MEDIUM")
            notes = request.form.get("notes", "").strip()
            session_date_str = request.form.get("session_time", "").strip()

            if not subject_id or not Subject.find_by_id(subject_id, student_id):
                flash("Please choose a valid subject.", "danger")
                return redirect(url_for("app.sessions_quick_log"))

            if not title:
                sub = Subject.find_by_id(subject_id, student_id)
                title = f"Self-Study: {sub['name']}" if sub else "Quick Study Log"

            session_time = None
            if session_date_str:
                try:
                    clean_time = session_date_str.replace("T", " ")
                    if len(clean_time) == 16:
                        session_time = datetime.strptime(clean_time, "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        session_time = datetime.strptime(clean_time, "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")
                except ValueError:
                    session_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Link task if valid
            if task_id and not Task.find_by_id(task_id, student_id):
                task_id = None

            StudySession.quick_log(
                user_id=student_id,
                subject_id=subject_id,
                title=title,
                actual_duration_minutes=actual_duration,
                focus_rating=focus_rating,
                distraction_level=distraction_level,
                energy_level=energy_level,
                task_id=task_id,
                notes=notes,
                session_time=session_time
            )

            # Check if student marked task completed
            if task_id and request.form.get("mark_task_completed") == "1":
                Task.update_status(task_id, student_id, "COMPLETED")
                Task.record_revision(task_id, student_id)

            flash("Study session successfully logged! Focus metrics recorded.", "success")
            return redirect(url_for("app.sessions_index"))

        tasks = Task.get_by_user(student_id)
        default_time = datetime.now().strftime("%Y-%m-%dT%H:%M")
        return render_template(
            "app/sessions/quick_log.html",
            subjects=subjects,
            tasks=tasks,
            default_time=default_time,
            distraction_levels=StudySession.DISTRACTION_LEVELS,
            energy_levels=StudySession.ENERGY_LEVELS
        )

    @staticmethod
    def log(session_id):
        """Form and handler for post-study reflection on a scheduled study block."""
        student_id = g.current_student["id"]
        session = StudySession.find_by_id(session_id, student_id)

        if not session:
            flash("Study session not found.", "danger")
            return redirect(url_for("app.sessions_index"))

        if request.method == "POST":
            actual_duration = request.form.get("actual_duration_minutes", type=int) or session["duration_minutes"]
            focus_rating = request.form.get("focus_rating", type=int) or 3
            distraction_level = request.form.get("distraction_level", "LOW")
            energy_level = request.form.get("energy_level", "MEDIUM")
            notes = request.form.get("notes", "").strip()

            StudySession.log_completion(
                session_id=session_id,
                user_id=student_id,
                actual_duration_minutes=actual_duration,
                focus_rating=focus_rating,
                distraction_level=distraction_level,
                energy_level=energy_level,
                notes=notes
            )

            # Optional task status/revision update
            if session.get("task_id"):
                if request.form.get("mark_task_completed") == "1":
                    Task.update_status(session["task_id"], student_id, "COMPLETED")
                Task.record_revision(session["task_id"], student_id)

            flash(f"Completed! Logged {actual_duration} minutes with {focus_rating}-star focus.", "success")
            return redirect(url_for("app.sessions_index"))

        return render_template(
            "app/sessions/log.html",
            session=session,
            distraction_levels=StudySession.DISTRACTION_LEVELS,
            energy_levels=StudySession.ENERGY_LEVELS
        )

    @staticmethod
    def mark_missed(session_id):
        """Mark an unfulfilled scheduled session as missed."""
        student_id = g.current_student["id"]
        session = StudySession.find_by_id(session_id, student_id)

        if not session:
            flash("Study session not found.", "danger")
            return redirect(url_for("app.sessions_index"))

        notes = request.form.get("notes", "").strip()
        StudySession.mark_missed(session_id, student_id, notes=notes)

        flash("Session marked as missed. Your AI Radar will factor this into upcoming recovery schedules.", "warning")
        return redirect(url_for("app.sessions_index"))

    @staticmethod
    def edit(session_id):
        """Edit or reschedule an upcoming study session."""
        student_id = g.current_student["id"]
        session = StudySession.find_by_id(session_id, student_id)

        if not session:
            flash("Study session not found.", "danger")
            return redirect(url_for("app.sessions_index"))

        subjects = Subject.get_by_user(student_id, status=1)
        tasks = Task.get_by_user(student_id)

        if request.method == "POST":
            subject_id = request.form.get("subject_id", type=int)
            task_id = request.form.get("task_id", type=int)
            title = request.form.get("title", "").strip()
            start_time_str = request.form.get("start_time", "").strip()
            duration_minutes = request.form.get("duration_minutes", type=int) or 45
            notes = request.form.get("notes", "").strip()

            if not subject_id or not Subject.find_by_id(subject_id, student_id):
                flash("Please choose a valid subject.", "danger")
                return redirect(url_for("app.sessions_edit", session_id=session_id))

            if not title:
                title = session["title"]

            try:
                clean_start = start_time_str.replace("T", " ")
                if len(clean_start) == 16:
                    start_dt = datetime.strptime(clean_start, "%Y-%m-%d %H:%M")
                else:
                    start_dt = datetime.strptime(clean_start, "%Y-%m-%d %H:%M:%S")
                end_dt = start_dt + timedelta(minutes=duration_minutes)
            except ValueError:
                flash("Invalid date format. Please pick a valid datetime.", "danger")
                return redirect(url_for("app.sessions_edit", session_id=session_id))

            if task_id and not Task.find_by_id(task_id, student_id):
                task_id = None

            StudySession.update(
                session_id=session_id,
                user_id=student_id,
                title=title,
                subject_id=subject_id,
                task_id=task_id,
                start_time=start_dt.strftime("%Y-%m-%d %H:%M:%S"),
                end_time=end_dt.strftime("%Y-%m-%d %H:%M:%S"),
                duration_minutes=duration_minutes,
                notes=notes
            )

            flash("Study session updated successfully.", "success")
            return redirect(url_for("app.sessions_index"))

        # Convert start_time to datetime-local format YYYY-MM-DDTHH:MM
        formatted_start = ""
        if session.get("start_time"):
            formatted_start = str(session["start_time"])[:16].replace(" ", "T")

        return render_template(
            "app/sessions/edit.html",
            session=session,
            subjects=subjects,
            tasks=tasks,
            formatted_start=formatted_start
        )

    @staticmethod
    def delete(session_id):
        """Cancel/delete a study session."""
        student_id = g.current_student["id"]
        session = StudySession.find_by_id(session_id, student_id)

        if not session:
            flash("Study session not found.", "danger")
            return redirect(url_for("app.sessions_index"))

        StudySession.delete(session_id, student_id)
        flash("Study session removed.", "info")
        return redirect(url_for("app.sessions_index"))
