"""
Student App - Exam & Assessment Controller
------------------------------------------
Handles academic assessment scheduling, countdown tracking, and syllabus coverage:
- Listing scheduled assessments (Midterms, Finals, Quizzes, Lab Exams, Presentations)
- Urgency indicators (Urgent <=3 days, Approaching <=7 days, Scheduled, Past)
- Assessment creation with course weightages, target scores, and linked topics
- Detailed assessment overview with coverage progress bar & AI Risk Radar CTA
- Editing assessment parameters and dates
- Deleting assessments with clean topic unlinking
All operations are strictly isolated to the authenticated student (g.current_student).
"""

from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, g
from core import query, query_one, execute
from app.models.exam import Exam
from app.models.subject import Subject
from app.models.task import Task


class AppExamController:
    """Controller managing exam schedules and assessment milestones for students."""

    @staticmethod
    def index():
        """Timeline and list view of student assessments with countdown badges."""
        user = g.current_student
        search = request.args.get("search", "").strip()
        exam_type = request.args.get("type", "all").strip().upper()
        timeframe = request.args.get("timeframe", "upcoming").strip().lower()
        subject_id_raw = request.args.get("subject_id", "").strip()

        subject_id = int(subject_id_raw) if subject_id_raw.isdigit() else None
        clean_type = exam_type if exam_type in Exam.EXAM_TYPES else None
        clean_timeframe = timeframe if timeframe in ["upcoming", "past", "all"] else "upcoming"

        exams = Exam.get_by_user(
            user_id=user["id"],
            subject_id=subject_id,
            exam_type=clean_type,
            search=search,
            timeframe=clean_timeframe if clean_timeframe != "all" else None
        )
        stats = Exam.get_summary_stats(user["id"])
        subjects = Subject.get_by_user(user["id"], status=1)

        return render_template(
            "app/exams/index.html",
            exams=exams,
            stats=stats,
            subjects=subjects,
            selected_subject_id=subject_id,
            search=search,
            selected_type=exam_type.lower(),
            selected_timeframe=clean_timeframe,
            exam_types=Exam.EXAM_TYPES,
            exam_type_map=Exam.EXAM_TYPE_MAP
        )

    @staticmethod
    def create():
        """Schedule a new academic assessment."""
        user = g.current_student
        subjects = Subject.get_by_user(user["id"], status=1)

        if not subjects:
            flash("Please add at least one academic subject before scheduling exams.", "warning")
            return redirect(url_for("app.subjects_create"))

        preselected_subject_id = request.args.get("subject_id", "")

        # Available unlinked syllabus topics for immediate association
        unlinked_topics = query(
            "SELECT id, title, subject_id, difficulty, priority FROM tasks WHERE user_id = :uid AND exam_id IS NULL AND status = 1 ORDER BY subject_id, title",
            {"uid": user["id"]}
        )

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            subject_id_raw = request.form.get("subject_id", "").strip()
            exam_type = request.form.get("exam_type", "FINAL").strip().upper()
            exam_date_raw = request.form.get("exam_date", "").strip()

            errors = []
            if not title:
                errors.append("Assessment title is required.")
            elif len(title) > 120:
                errors.append("Assessment title cannot exceed 120 characters.")

            if not subject_id_raw.isdigit():
                errors.append("Please select a valid academic course.")
                subject_id = None
            else:
                subject_id = int(subject_id_raw)
                if not any(s["id"] == subject_id for s in subjects):
                    errors.append("Selected subject does not exist or access denied.")

            if exam_type not in Exam.EXAM_TYPES:
                exam_type = "FINAL"

            # Validate exam datetime
            exam_date = None
            if not exam_date_raw:
                errors.append("Assessment date and time are required.")
            else:
                try:
                    clean_dt = exam_date_raw.replace("T", " ")
                    if len(clean_dt) == 10:
                        clean_dt += " 09:00:00"
                    elif len(clean_dt) == 16:
                        clean_dt += ":00"
                    datetime.strptime(clean_dt, "%Y-%m-%d %H:%M:%S")
                    exam_date = clean_dt
                except ValueError:
                    errors.append("Assessment date must be a valid date/time (YYYY-MM-DD HH:MM).")

            try:
                target_score = float(request.form.get("target_score_percentage", 85.0))
                if not (1.0 <= target_score <= 100.0):
                    errors.append("Target score must be between 1% and 100%.")
            except (ValueError, TypeError):
                errors.append("Target score must be a valid percentage.")
                target_score = 85.0

            try:
                weightage = float(request.form.get("weightage_in_course", 40.0))
                if not (1.0 <= weightage <= 100.0):
                    errors.append("Course weightage must be between 1% and 100%.")
            except (ValueError, TypeError):
                errors.append("Course weightage must be a valid percentage.")
                weightage = 40.0

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/exams/create.html",
                    form_data=request.form,
                    subjects=subjects,
                    unlinked_topics=unlinked_topics,
                    exam_types=Exam.EXAM_TYPES,
                    exam_type_map=Exam.EXAM_TYPE_MAP
                )

            # Insert Exam record
            Exam.create(
                user_id=user["id"],
                subject_id=subject_id,
                title=title,
                exam_type=exam_type,
                exam_date=exam_date,
                target_score_percentage=target_score,
                weightage_in_course=weightage
            )

            # Retrieve inserted exam id
            new_exam = query_one(
                "SELECT id FROM exams WHERE user_id = :uid AND subject_id = :sid AND title = :title ORDER BY id DESC LIMIT 1",
                {"uid": user["id"], "sid": subject_id, "title": title}
            )

            # Associate any checked topics with this exam
            selected_topic_ids = request.form.getlist("topic_ids")
            if new_exam and selected_topic_ids:
                valid_ids = [int(tid) for tid in selected_topic_ids if tid.isdigit()]
                if valid_ids:
                    placeholders = ",".join(str(tid) for tid in valid_ids)
                    execute(
                        f"UPDATE tasks SET exam_id = :eid, updated_at = CURRENT_TIMESTAMP WHERE user_id = :uid AND id IN ({placeholders})",
                        {"eid": new_exam["id"], "uid": user["id"]}
                    )

            flash(f"Assessment '{title}' has been scheduled successfully!", "success")
            return redirect(url_for("app.exams_index"))

        return render_template(
            "app/exams/create.html",
            form_data={
                "subject_id": preselected_subject_id,
                "exam_type": "FINAL",
                "target_score_percentage": 85.0,
                "weightage_in_course": 40.0
            },
            subjects=subjects,
            unlinked_topics=unlinked_topics,
            exam_types=Exam.EXAM_TYPES,
            exam_type_map=Exam.EXAM_TYPE_MAP
        )

    @staticmethod
    def show(exam_id):
        """Assessment overview with countdown, linked chapters, and AI Radar CTA."""
        user = g.current_student
        exam = Exam.find_by_id(exam_id, user_id=user["id"])

        if not exam:
            flash("Assessment not found or access denied.", "danger")
            return redirect(url_for("app.exams_index"))

        # Fetch linked topics for this exam
        linked_topics = query(
            """
            SELECT t.*, s.name as subject_name, s.color_accent
            FROM tasks t
            JOIN subjects s ON t.subject_id = s.id
            WHERE t.exam_id = :eid AND t.user_id = :uid AND t.status = 1
            ORDER BY (t.task_status = 'COMPLETED') ASC, (t.difficulty = 'HARD') DESC, t.id ASC
            """,
            {"eid": exam_id, "uid": user["id"]}
        )

        # Fetch unassigned topics under the same subject
        available_topics = query(
            """
            SELECT t.*
            FROM tasks t
            WHERE t.subject_id = :sid AND (t.exam_id IS NULL OR t.exam_id != :eid) 
              AND t.user_id = :uid AND t.status = 1
            ORDER BY t.title ASC
            """,
            {"sid": exam["subject_id"], "eid": exam_id, "uid": user["id"]}
        )

        return render_template(
            "app/exams/show.html",
            exam=exam,
            linked_topics=linked_topics,
            available_topics=available_topics,
            exam_type_map=Exam.EXAM_TYPE_MAP,
            difficulty_map=Task.DIFFICULTY_MAP,
            priority_map=Task.PRIORITY_MAP
        )

    @staticmethod
    def link_topics(exam_id):
        """Quickly link or unlink topics to an exam."""
        user = g.current_student
        exam = Exam.find_by_id(exam_id, user_id=user["id"])

        if not exam:
            flash("Assessment not found or access denied.", "danger")
            return redirect(url_for("app.exams_index"))

        action = request.form.get("action", "link")
        topic_id = request.form.get("topic_id")

        if topic_id and topic_id.isdigit():
            tid = int(topic_id)
            if action == "link":
                execute(
                    "UPDATE tasks SET exam_id = :eid, updated_at = CURRENT_TIMESTAMP WHERE id = :tid AND user_id = :uid",
                    {"eid": exam_id, "tid": tid, "uid": user["id"]}
                )
                flash("Topic linked to assessment syllabus.", "success")
            elif action == "unlink":
                execute(
                    "UPDATE tasks SET exam_id = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = :tid AND user_id = :uid AND exam_id = :eid",
                    {"tid": tid, "uid": user["id"], "eid": exam_id}
                )
                flash("Topic removed from assessment syllabus.", "info")

        return redirect(url_for("app.exams_show", exam_id=exam_id))

    @staticmethod
    def edit(exam_id):
        """Edit assessment parameters, reschedule, or adjust target score/weightage."""
        user = g.current_student
        exam = Exam.find_by_id(exam_id, user_id=user["id"])

        if not exam:
            flash("Assessment not found or access denied.", "danger")
            return redirect(url_for("app.exams_index"))

        subjects = Subject.get_by_user(user["id"], status=1)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            subject_id_raw = request.form.get("subject_id", "").strip()
            exam_type = request.form.get("exam_type", exam["exam_type"]).strip().upper()
            exam_date_raw = request.form.get("exam_date", "").strip()

            errors = []
            if not title:
                errors.append("Assessment title is required.")
            elif len(title) > 120:
                errors.append("Assessment title cannot exceed 120 characters.")

            if not subject_id_raw.isdigit():
                errors.append("Please select a valid academic course.")
                subject_id = exam["subject_id"]
            else:
                subject_id = int(subject_id_raw)
                if not any(s["id"] == subject_id for s in subjects):
                    errors.append("Selected subject is invalid or access denied.")

            if exam_type not in Exam.EXAM_TYPES:
                exam_type = exam["exam_type"]

            exam_date = exam["exam_date"]
            if exam_date_raw:
                try:
                    clean_dt = exam_date_raw.replace("T", " ")
                    if len(clean_dt) == 10:
                        clean_dt += " 09:00:00"
                    elif len(clean_dt) == 16:
                        clean_dt += ":00"
                    datetime.strptime(clean_dt, "%Y-%m-%d %H:%M:%S")
                    exam_date = clean_dt
                except ValueError:
                    errors.append("Assessment date must be a valid date/time (YYYY-MM-DD HH:MM).")

            try:
                target_score = float(request.form.get("target_score_percentage", exam["target_score_percentage"]))
                if not (1.0 <= target_score <= 100.0):
                    errors.append("Target score must be between 1% and 100%.")
            except (ValueError, TypeError):
                errors.append("Target score must be a valid percentage.")
                target_score = exam["target_score_percentage"]

            try:
                weightage = float(request.form.get("weightage_in_course", exam["weightage_in_course"]))
                if not (1.0 <= weightage <= 100.0):
                    errors.append("Course weightage must be between 1% and 100%.")
            except (ValueError, TypeError):
                errors.append("Course weightage must be a valid percentage.")
                weightage = exam["weightage_in_course"]

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/exams/edit.html",
                    exam=exam,
                    form_data=request.form,
                    subjects=subjects,
                    exam_types=Exam.EXAM_TYPES,
                    exam_type_map=Exam.EXAM_TYPE_MAP
                )

            Exam.update(
                exam_id=exam_id,
                user_id=user["id"],
                subject_id=subject_id,
                title=title,
                exam_type=exam_type,
                exam_date=exam_date,
                target_score_percentage=target_score,
                weightage_in_course=weightage
            )

            flash(f"Assessment '{title}' has been updated successfully!", "success")
            return redirect(url_for("app.exams_show", exam_id=exam_id))

        return render_template(
            "app/exams/edit.html",
            exam=exam,
            form_data={},
            subjects=subjects,
            exam_types=Exam.EXAM_TYPES,
            exam_type_map=Exam.EXAM_TYPE_MAP
        )

    @staticmethod
    def delete(exam_id):
        """Delete an exam schedule and cleanly unlink tasks."""
        user = g.current_student
        exam = Exam.find_by_id(exam_id, user_id=user["id"])

        if not exam:
            flash("Assessment not found or access denied.", "danger")
            return redirect(url_for("app.exams_index"))

        Exam.delete(exam_id, user["id"])
        flash(f"Assessment '{exam['title']}' was removed. Associated syllabus topics have been preserved.", "success")
        return redirect(url_for("app.exams_index"))
