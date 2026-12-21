"""
Student App - Task & Syllabus Controller
----------------------------------------
Handles syllabus topic breakdowns, cognitive load ratings, and study tasks:
- Listing topics with dynamic search, filter by subject, status, priority, and difficulty
- Adding new topics under academic subjects with cognitive parameters
- Topic detail view with linked exams, revision counter, and study session logs
- Editing topic parameters
- Inline updates for task status (PENDING, IN_PROGRESS, COMPLETED)
- Interactive 1–5 star confidence rating adjustments
- Spaced repetition revision logging
- Deleting topics
All operations are strictly isolated to the authenticated student (g.current_student).
"""

from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, g, jsonify
from core import query
from app.models.task import Task
from app.models.subject import Subject


class AppTaskController:
    """Controller managing syllabus topics and study tasks for students."""

    @staticmethod
    def index():
        """List all tasks/topics owned by the student with filter toolbar & summary stats."""
        user = g.current_student
        search = request.args.get("search", "").strip()
        status_filter = request.args.get("status", "all").strip().upper()
        priority_filter = request.args.get("priority", "all").strip().upper()
        difficulty_filter = request.args.get("difficulty", "all").strip().upper()
        subject_id_raw = request.args.get("subject_id", "").strip()

        subject_id = int(subject_id_raw) if subject_id_raw.isdigit() else None
        task_status = status_filter if status_filter in Task.STATUS_CHOICES else None
        priority = priority_filter if priority_filter in Task.PRIORITY_CHOICES else None
        difficulty = difficulty_filter if difficulty_filter in Task.DIFFICULTY_CHOICES else None

        tasks = Task.get_by_user(
            user_id=user["id"],
            subject_id=subject_id,
            task_status=task_status,
            priority=priority,
            difficulty=difficulty,
            search=search
        )
        stats = Task.get_summary_stats(user["id"], subject_id=subject_id)
        subjects = Subject.get_by_user(user["id"], status=1)

        return render_template(
            "app/tasks/index.html",
            tasks=tasks,
            stats=stats,
            subjects=subjects,
            selected_subject_id=subject_id,
            search=search,
            status_filter=status_filter.lower(),
            priority_filter=priority_filter.lower(),
            difficulty_filter=difficulty_filter.lower(),
            difficulty_map=Task.DIFFICULTY_MAP,
            priority_map=Task.PRIORITY_MAP,
            knowledge_map=Task.KNOWLEDGE_MAP,
            status_map=Task.STATUS_MAP,
            difficulty_choices=Task.DIFFICULTY_CHOICES,
            priority_choices=Task.PRIORITY_CHOICES,
            status_choices=Task.STATUS_CHOICES
        )

    @staticmethod
    def create():
        """Create a new syllabus topic / task under an academic subject."""
        user = g.current_student
        subjects = Subject.get_by_user(user["id"], status=1)

        # Check if student has active subjects
        if not subjects:
            flash("Please add at least one academic subject before creating syllabus topics.", "warning")
            return redirect(url_for("app.subjects_create"))

        # Fetch upcoming exams for linking
        exams = query(
            "SELECT id, title, exam_date FROM exams WHERE user_id = :uid AND status = 1 ORDER BY exam_date ASC",
            {"uid": user["id"]}
        )

        preselected_subject_id = request.args.get("subject_id", "")
        preselected_exam_id = request.args.get("exam_id", "")

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip() or None
            subject_id_raw = request.form.get("subject_id", "").strip()
            exam_id_raw = request.form.get("exam_id", "").strip()
            deadline_raw = request.form.get("deadline", "").strip()
            difficulty = request.form.get("difficulty", "MEDIUM").strip().upper()
            priority = request.form.get("priority", "MEDIUM").strip().upper()
            prior_knowledge = request.form.get("prior_knowledge", "BASIC").strip().upper()

            errors = []
            if not title:
                errors.append("Topic title is required.")
            elif len(title) > 150:
                errors.append("Topic title cannot exceed 150 characters.")

            if not subject_id_raw.isdigit():
                errors.append("Please select a valid academic subject.")
                subject_id = None
            else:
                subject_id = int(subject_id_raw)
                # Verify student owns this subject
                valid_subject = any(s["id"] == subject_id for s in subjects)
                if not valid_subject:
                    errors.append("Selected subject does not exist or access denied.")

            exam_id = int(exam_id_raw) if exam_id_raw.isdigit() else None
            if exam_id:
                valid_exam = any(e["id"] == exam_id for e in exams)
                if not valid_exam:
                    errors.append("Selected exam is invalid.")
                    exam_id = None

            try:
                duration = int(request.form.get("estimated_duration_minutes", 60))
                if not (5 <= duration <= 720):
                    errors.append("Estimated duration must be between 5 and 720 minutes.")
            except (ValueError, TypeError):
                errors.append("Duration must be a valid number of minutes.")
                duration = 60

            try:
                confidence = int(request.form.get("confidence_rating", 0))
                if not (0 <= confidence <= 5):
                    errors.append("Confidence rating must be between 0 and 5.")
            except (ValueError, TypeError):
                confidence = 0

            # Parse optional deadline
            deadline = None
            if deadline_raw:
                try:
                    # Accepts YYYY-MM-DD or YYYY-MM-DDTHH:MM
                    clean_dt = deadline_raw.replace("T", " ")
                    if len(clean_dt) == 10:
                        clean_dt += " 23:59:59"
                    elif len(clean_dt) == 16:
                        clean_dt += ":00"
                    datetime.strptime(clean_dt, "%Y-%m-%d %H:%M:%S")
                    deadline = clean_dt
                except ValueError:
                    errors.append("Deadline must be a valid date/time (YYYY-MM-DD HH:MM).")

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/tasks/create.html",
                    form_data=request.form,
                    subjects=subjects,
                    exams=exams,
                    difficulty_choices=Task.DIFFICULTY_CHOICES,
                    priority_choices=Task.PRIORITY_CHOICES,
                    knowledge_choices=Task.KNOWLEDGE_CHOICES,
                    difficulty_map=Task.DIFFICULTY_MAP,
                    priority_map=Task.PRIORITY_MAP,
                    knowledge_map=Task.KNOWLEDGE_MAP
                )

            Task.create(
                user_id=user["id"],
                subject_id=subject_id,
                title=title,
                description=description,
                deadline=deadline,
                estimated_duration_minutes=duration,
                difficulty=difficulty,
                priority=priority,
                prior_knowledge=prior_knowledge,
                confidence_rating=confidence,
                exam_id=exam_id
            )

            flash(f"Topic '{title}' has been added to your syllabus!", "success")
            return redirect(url_for("app.tasks_index", subject_id=subject_id))

        return render_template(
            "app/tasks/create.html",
            form_data={
                "subject_id": preselected_subject_id,
                "exam_id": preselected_exam_id,
                "difficulty": "MEDIUM",
                "priority": "MEDIUM",
                "prior_knowledge": "BASIC",
                "estimated_duration_minutes": 60,
                "confidence_rating": 3
            },
            subjects=subjects,
            exams=exams,
            difficulty_choices=Task.DIFFICULTY_CHOICES,
            priority_choices=Task.PRIORITY_CHOICES,
            knowledge_choices=Task.KNOWLEDGE_CHOICES,
            difficulty_map=Task.DIFFICULTY_MAP,
            priority_map=Task.PRIORITY_MAP,
            knowledge_map=Task.KNOWLEDGE_MAP
        )

    @staticmethod
    def show(task_id):
        """View topic breakdown, cognitive ratings, and study history logs."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            flash("Syllabus topic not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        # Fetch linked study sessions for this task
        sessions = query(
            """
            SELECT s.*, sub.name as subject_name, sub.color_accent
            FROM study_sessions s
            JOIN subjects sub ON s.subject_id = sub.id
            WHERE s.task_id = :task_id AND s.user_id = :user_id
            ORDER BY s.start_time DESC
            """,
            {"task_id": task_id, "user_id": user["id"]}
        )

        return render_template(
            "app/tasks/show.html",
            task=task,
            sessions=sessions,
            difficulty_map=Task.DIFFICULTY_MAP,
            priority_map=Task.PRIORITY_MAP,
            knowledge_map=Task.KNOWLEDGE_MAP,
            status_map=Task.STATUS_MAP
        )

    @staticmethod
    def edit(task_id):
        """Edit syllabus topic parameters and cognitive ratings."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            flash("Syllabus topic not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        subjects = Subject.get_by_user(user["id"], status=1)
        exams = query(
            "SELECT id, title, exam_date FROM exams WHERE user_id = :uid AND status = 1 ORDER BY exam_date ASC",
            {"uid": user["id"]}
        )

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip() or None
            subject_id_raw = request.form.get("subject_id", "").strip()
            exam_id_raw = request.form.get("exam_id", "").strip()
            deadline_raw = request.form.get("deadline", "").strip()
            difficulty = request.form.get("difficulty", task["difficulty"]).strip().upper()
            priority = request.form.get("priority", task["priority"]).strip().upper()
            prior_knowledge = request.form.get("prior_knowledge", task["prior_knowledge"]).strip().upper()

            errors = []
            if not title:
                errors.append("Topic title is required.")
            elif len(title) > 150:
                errors.append("Topic title cannot exceed 150 characters.")

            if not subject_id_raw.isdigit():
                errors.append("Please select a valid academic subject.")
                subject_id = task["subject_id"]
            else:
                subject_id = int(subject_id_raw)
                valid_subject = any(s["id"] == subject_id for s in subjects)
                if not valid_subject:
                    errors.append("Selected subject is invalid or access denied.")

            exam_id = int(exam_id_raw) if exam_id_raw.isdigit() else None
            if exam_id:
                valid_exam = any(e["id"] == exam_id for e in exams)
                if not valid_exam:
                    errors.append("Selected exam is invalid.")
                    exam_id = None

            try:
                duration = int(request.form.get("estimated_duration_minutes", task["estimated_duration_minutes"]))
                if not (5 <= duration <= 720):
                    errors.append("Estimated duration must be between 5 and 720 minutes.")
            except (ValueError, TypeError):
                errors.append("Duration must be a valid number of minutes.")
                duration = task["estimated_duration_minutes"]

            try:
                confidence = int(request.form.get("confidence_rating", task["confidence_rating"]))
                if not (0 <= confidence <= 5):
                    errors.append("Confidence rating must be between 0 and 5.")
            except (ValueError, TypeError):
                confidence = task["confidence_rating"]

            deadline = None
            if deadline_raw:
                try:
                    clean_dt = deadline_raw.replace("T", " ")
                    if len(clean_dt) == 10:
                        clean_dt += " 23:59:59"
                    elif len(clean_dt) == 16:
                        clean_dt += ":00"
                    datetime.strptime(clean_dt, "%Y-%m-%d %H:%M:%S")
                    deadline = clean_dt
                except ValueError:
                    errors.append("Deadline must be a valid date/time (YYYY-MM-DD HH:MM).")
            else:
                deadline = task["deadline"]

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/tasks/edit.html",
                    task=task,
                    form_data=request.form,
                    subjects=subjects,
                    exams=exams,
                    difficulty_choices=Task.DIFFICULTY_CHOICES,
                    priority_choices=Task.PRIORITY_CHOICES,
                    knowledge_choices=Task.KNOWLEDGE_CHOICES,
                    difficulty_map=Task.DIFFICULTY_MAP,
                    priority_map=Task.PRIORITY_MAP,
                    knowledge_map=Task.KNOWLEDGE_MAP
                )

            Task.update(
                task_id=task_id,
                user_id=user["id"],
                subject_id=subject_id,
                title=title,
                description=description,
                deadline=deadline,
                estimated_duration_minutes=duration,
                difficulty=difficulty,
                priority=priority,
                prior_knowledge=prior_knowledge,
                confidence_rating=confidence,
                exam_id=exam_id
            )

            flash(f"Topic '{title}' has been updated successfully!", "success")
            return redirect(url_for("app.tasks_show", task_id=task_id))

        return render_template(
            "app/tasks/edit.html",
            task=task,
            form_data={},
            subjects=subjects,
            exams=exams,
            difficulty_choices=Task.DIFFICULTY_CHOICES,
            priority_choices=Task.PRIORITY_CHOICES,
            knowledge_choices=Task.KNOWLEDGE_CHOICES,
            difficulty_map=Task.DIFFICULTY_MAP,
            priority_map=Task.PRIORITY_MAP,
            knowledge_map=Task.KNOWLEDGE_MAP
        )

    @staticmethod
    def update_status(task_id):
        """Quick inline toggle/update of task progress status."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            if request.is_json:
                return jsonify({"success": False, "message": "Task not found"}), 404
            flash("Task not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        new_status = ""
        if request.is_json:
            data = request.get_json(silent=True) or {}
            new_status = data.get("task_status", "")
        else:
            new_status = request.form.get("task_status", "")

        new_status = new_status.strip().upper()
        if new_status not in Task.STATUS_CHOICES:
            # Cycle through PENDING -> IN_PROGRESS -> COMPLETED -> PENDING
            current = task["task_status"]
            if current == "PENDING":
                new_status = "IN_PROGRESS"
            elif current == "IN_PROGRESS":
                new_status = "COMPLETED"
            else:
                new_status = "PENDING"

        Task.update_status(task_id, user["id"], new_status)

        if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({
                "success": True,
                "task_id": task_id,
                "new_status": new_status,
                "status_info": Task.STATUS_MAP.get(new_status, {})
            })

        flash(f"Status for '{task['title']}' changed to {new_status.title()}.", "success")
        next_url = request.referrer or url_for("app.tasks_index")
        return redirect(next_url)

    @staticmethod
    def update_confidence(task_id):
        """Quick 1–5 star confidence rating adjuster."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            if request.is_json:
                return jsonify({"success": False, "message": "Task not found"}), 404
            flash("Task not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        rating = None
        if request.is_json:
            data = request.get_json(silent=True) or {}
            rating = data.get("confidence_rating")
        else:
            rating = request.form.get("confidence_rating")

        try:
            rating = max(1, min(5, int(rating)))
        except (ValueError, TypeError):
            rating = 3

        Task.update_confidence(task_id, user["id"], rating)

        if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({
                "success": True,
                "task_id": task_id,
                "confidence_rating": rating
            })

        flash(f"Confidence rating for '{task['title']}' updated to {rating} stars.", "info")
        next_url = request.referrer or url_for("app.tasks_index")
        return redirect(next_url)

    @staticmethod
    def record_revision(task_id):
        """Spaced repetition revision count increment."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            flash("Task not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        Task.record_revision(task_id, user["id"])
        flash(f"Revision logged for '{task['title']}'! Revision count incremented.", "success")
        next_url = request.referrer or url_for("app.tasks_show", task_id=task_id)
        return redirect(next_url)

    @staticmethod
    def delete(task_id):
        """Delete a syllabus topic."""
        user = g.current_student
        task = Task.find_by_id(task_id, user_id=user["id"])

        if not task:
            flash("Task not found or access denied.", "danger")
            return redirect(url_for("app.tasks_index"))

        Task.delete(task_id, user["id"])
        flash(f"Topic '{task['title']}' has been deleted.", "success")
        return redirect(url_for("app.tasks_index"))
