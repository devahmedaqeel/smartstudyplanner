"""
Student App - Subject Controller
--------------------------------
Handles academic subject and course management workflows for students:
- Listing subjects with study load summary statistics
- Creating a new academic course
- Viewing subject details and linked syllabus progress
- Editing academic parameters (credits, difficulty, weekly target, target grade)
- Toggling active/archived status
- Deleting subjects
All operations are strictly isolated to the authenticated student (g.current_student).
"""

from flask import render_template, request, redirect, url_for, flash, g
from core import query
from app.models.subject import Subject


class AppSubjectController:
    """Controller managing academic courses for students."""

    @staticmethod
    def index():
        """List all subjects owned by the student with study load metrics."""
        user = g.current_student
        search = request.args.get("search", "").strip()
        status_filter = request.args.get("status", "all").strip().lower()

        status_val = None
        if status_filter == "active":
            status_val = 1
        elif status_filter == "archived":
            status_val = 0

        subjects = Subject.get_by_user(user["id"], status=status_val, search=search)
        stats = Subject.get_summary_stats(user["id"])

        return render_template(
            "app/subjects/index.html",
            subjects=subjects,
            stats=stats,
            search=search,
            status_filter=status_filter,
            difficulty_map=Subject.DIFFICULTY_MAP
        )

    @staticmethod
    def create():
        """Create a new academic subject."""
        user = g.current_student

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            code = request.form.get("code", "").strip() or None
            color_accent = request.form.get("color_accent", "#2563eb").strip()
            target_grade = request.form.get("target_grade", "A").strip()

            # Input Validations
            errors = []
            if not name:
                errors.append("Subject name is required.")
            elif len(name) > 100:
                errors.append("Subject name must be under 100 characters.")

            if code and len(code) > 20:
                errors.append("Course code must be under 20 characters.")

            try:
                credit_hours = int(request.form.get("credit_hours", 3))
                if not (1 <= credit_hours <= 12):
                    errors.append("Credit hours must be between 1 and 12.")
            except (ValueError, TypeError):
                errors.append("Credit hours must be a valid number.")
                credit_hours = 3

            try:
                difficulty_baseline = int(request.form.get("difficulty_baseline", 3))
                if not (1 <= difficulty_baseline <= 5):
                    errors.append("Difficulty must be between 1 and 5.")
            except (ValueError, TypeError):
                errors.append("Difficulty must be an integer from 1 to 5.")
                difficulty_baseline = 3

            try:
                weekly_target_hours = float(request.form.get("weekly_target_hours", 5.0))
                if not (0.5 <= weekly_target_hours <= 40.0):
                    errors.append("Weekly target study hours must be between 0.5 and 40.0 hours.")
            except (ValueError, TypeError):
                errors.append("Weekly target study hours must be a valid number.")
                weekly_target_hours = 5.0

            if target_grade not in Subject.GRADE_CHOICES:
                target_grade = "A"

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/subjects/create.html",
                    form_data=request.form,
                    color_presets=Subject.COLOR_PRESETS,
                    grade_choices=Subject.GRADE_CHOICES,
                    difficulty_map=Subject.DIFFICULTY_MAP
                )

            # Insert Record
            Subject.create(
                user_id=user["id"],
                name=name,
                code=code,
                color_accent=color_accent,
                credit_hours=credit_hours,
                difficulty_baseline=difficulty_baseline,
                weekly_target_hours=weekly_target_hours,
                target_grade=target_grade
            )

            flash(f"Subject '{name}' has been added successfully!", "success")
            return redirect(url_for("app.subjects_index"))

        return render_template(
            "app/subjects/create.html",
            form_data={},
            color_presets=Subject.COLOR_PRESETS,
            grade_choices=Subject.GRADE_CHOICES,
            difficulty_map=Subject.DIFFICULTY_MAP
        )

    @staticmethod
    def show(subject_id):
        """Display subject details, targets, and linked topics/exams."""
        user = g.current_student
        subject = Subject.find_by_id(subject_id, user_id=user["id"])

        if not subject:
            flash("Subject not found or access denied.", "danger")
            return redirect(url_for("app.subjects_index"))

        # Fetch linked tasks/topics
        tasks = query(
            "SELECT * FROM tasks WHERE subject_id = :subject_id AND user_id = :user_id ORDER BY priority DESC, created_at ASC",
            {"subject_id": subject_id, "user_id": user["id"]}
        )

        # Fetch linked exams
        exams = query(
            "SELECT * FROM exams WHERE subject_id = :subject_id AND user_id = :user_id ORDER BY exam_date ASC",
            {"subject_id": subject_id, "user_id": user["id"]}
        )

        return render_template(
            "app/subjects/show.html",
            subject=subject,
            tasks=tasks,
            exams=exams,
            difficulty_map=Subject.DIFFICULTY_MAP
        )

    @staticmethod
    def edit(subject_id):
        """Edit an existing academic subject."""
        user = g.current_student
        subject = Subject.find_by_id(subject_id, user_id=user["id"])

        if not subject:
            flash("Subject not found or access denied.", "danger")
            return redirect(url_for("app.subjects_index"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            code = request.form.get("code", "").strip() or None
            color_accent = request.form.get("color_accent", subject["color_accent"]).strip()
            target_grade = request.form.get("target_grade", subject["target_grade"]).strip()

            errors = []
            if not name:
                errors.append("Subject name is required.")
            elif len(name) > 100:
                errors.append("Subject name must be under 100 characters.")

            if code and len(code) > 20:
                errors.append("Course code must be under 20 characters.")

            try:
                credit_hours = int(request.form.get("credit_hours", subject["credit_hours"]))
                if not (1 <= credit_hours <= 12):
                    errors.append("Credit hours must be between 1 and 12.")
            except (ValueError, TypeError):
                errors.append("Credit hours must be a valid number.")
                credit_hours = subject["credit_hours"]

            try:
                difficulty_baseline = int(request.form.get("difficulty_baseline", subject["difficulty_baseline"]))
                if not (1 <= difficulty_baseline <= 5):
                    errors.append("Difficulty must be between 1 and 5.")
            except (ValueError, TypeError):
                errors.append("Difficulty must be an integer from 1 to 5.")
                difficulty_baseline = subject["difficulty_baseline"]

            try:
                weekly_target_hours = float(request.form.get("weekly_target_hours", subject["weekly_target_hours"]))
                if not (0.5 <= weekly_target_hours <= 40.0):
                    errors.append("Weekly target study hours must be between 0.5 and 40.0 hours.")
            except (ValueError, TypeError):
                errors.append("Weekly target study hours must be a valid number.")
                weekly_target_hours = subject["weekly_target_hours"]

            if target_grade not in Subject.GRADE_CHOICES:
                target_grade = subject["target_grade"]

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template(
                    "app/subjects/edit.html",
                    subject=subject,
                    form_data=request.form,
                    color_presets=Subject.COLOR_PRESETS,
                    grade_choices=Subject.GRADE_CHOICES,
                    difficulty_map=Subject.DIFFICULTY_MAP
                )

            Subject.update(
                subject_id=subject_id,
                user_id=user["id"],
                name=name,
                code=code,
                color_accent=color_accent,
                credit_hours=credit_hours,
                difficulty_baseline=difficulty_baseline,
                weekly_target_hours=weekly_target_hours,
                target_grade=target_grade
            )

            flash(f"Subject '{name}' has been updated successfully!", "success")
            return redirect(url_for("app.subjects_index"))

        return render_template(
            "app/subjects/edit.html",
            subject=subject,
            form_data={},
            color_presets=Subject.COLOR_PRESETS,
            grade_choices=Subject.GRADE_CHOICES,
            difficulty_map=Subject.DIFFICULTY_MAP
        )

    @staticmethod
    def toggle_status(subject_id):
        """Toggle active/archived status of a subject."""
        user = g.current_student
        subject = Subject.find_by_id(subject_id, user_id=user["id"])

        if not subject:
            flash("Subject not found or access denied.", "danger")
            return redirect(url_for("app.subjects_index"))

        Subject.toggle_status(subject_id, user["id"])
        new_state = "archived" if subject["status"] == 1 else "activated"
        flash(f"Subject '{subject['name']}' has been {new_state}.", "info")
        return redirect(url_for("app.subjects_index"))

    @staticmethod
    def delete(subject_id):
        """Delete a subject record and cascade."""
        user = g.current_student
        subject = Subject.find_by_id(subject_id, user_id=user["id"])

        if not subject:
            flash("Subject not found or access denied.", "danger")
            return redirect(url_for("app.subjects_index"))

        Subject.delete(subject_id, user["id"])
        flash(f"Subject '{subject['name']}' and its associated data were deleted successfully.", "success")
        return redirect(url_for("app.subjects_index"))
