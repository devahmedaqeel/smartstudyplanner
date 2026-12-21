from flask import render_template, request, redirect, url_for, flash
from app.models.user import User
from core import query_one


class AdminUserController:

    @staticmethod
    def index():
        search = request.args.get("search", "").strip()
        status = request.args.get("status", "").strip()

        students = User.get_students(search=search if search else None, status=status if status != "" else None)
        stats = User.count_students_stats()
        return render_template(
            "admin/users/index.html",
            students=students,
            search=search,
            status=status,
            stats=stats
        )

    @staticmethod
    def create():
        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip()
            password = request.form.get("password", "")
            timeslot = request.form.get("preferred_timeslot", "Evening")
            daily_hours = float(request.form.get("preferred_daily_hours", 3.0))
            duration = int(request.form.get("session_duration_minutes", 45))
            capacity = float(request.form.get("max_daily_capacity_hours", 6.0))

            if not full_name or not username or not email or not password:
                flash("All basic fields (name, username, email, password) are required.", "danger")
                return render_template("admin/users/create.html")

            if User.find_by_email(email):
                flash("Email is already registered by another user.", "danger")
                return render_template("admin/users/create.html")

            if User.find_by_username(username):
                flash("Username is already taken.", "danger")
                return render_template("admin/users/create.html")

            User.create(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                role="student",
                preferred_daily_hours=daily_hours,
                preferred_timeslot=timeslot,
                session_duration_minutes=duration,
                pace_factor=1.0,
                max_daily_capacity_hours=capacity
            )

            flash(f"Student '{full_name}' account created successfully!", "success")
            return redirect(url_for("admin.users_index"))

        return render_template("admin/users/create.html")

    @staticmethod
    def show(user_id):
        student = User.find_by_id(user_id)
        if not student:
            flash("Student record not found.", "danger")
            return redirect(url_for("admin.users_index"))

        summary = User.get_student_academic_summary(user_id)
        return render_template(
            "admin/users/show.html",
            student=student,
            summary=summary
        )

    @staticmethod
    def edit(user_id):
        student = User.find_by_id(user_id)
        if not student:
            flash("Student record not found.", "danger")
            return redirect(url_for("admin.users_index"))

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip()
            timeslot = request.form.get("preferred_timeslot", "Evening")
            daily_hours = float(request.form.get("preferred_daily_hours", 3.0))
            duration = int(request.form.get("session_duration_minutes", 45))
            capacity = float(request.form.get("max_daily_capacity_hours", 6.0))
            status = int(request.form.get("status", 1))

            if not full_name or not username or not email:
                flash("Full name, username, and email are required.", "danger")
                return render_template("admin/users/edit.html", student=student)

            existing_email = query_one("SELECT id FROM users WHERE email = :email AND id != :id", {"email": email, "id": user_id})
            if existing_email:
                flash("Email is already used by another account.", "danger")
                return render_template("admin/users/edit.html", student=student)

            existing_user = query_one("SELECT id FROM users WHERE username = :username AND id != :id", {"username": username, "id": user_id})
            if existing_user:
                flash("Username is already taken by another account.", "danger")
                return render_template("admin/users/edit.html", student=student)

            User.admin_update_student(
                user_id=user_id,
                full_name=full_name,
                email=email,
                username=username,
                preferred_daily_hours=daily_hours,
                preferred_timeslot=timeslot,
                session_duration_minutes=duration,
                pace_factor=student.get("pace_factor", 1.0),
                max_daily_capacity_hours=capacity,
                status=status
            )

            flash(f"Student details for '{full_name}' updated successfully!", "success")
            return redirect(url_for("admin.users_show", user_id=user_id))

        return render_template("admin/users/edit.html", student=student)

    @staticmethod
    def toggle_status(user_id):
        new_status = User.toggle_status(user_id)
        if new_status is None:
            flash("Student not found.", "danger")
        else:
            state_text = "activated" if new_status == 1 else "deactivated"
            flash(f"Student account has been {state_text}.", "info")

        return redirect(request.referrer or url_for("admin.users_index"))

    @staticmethod
    def reset_password(user_id):
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(new_password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return redirect(request.referrer or url_for("admin.users_show", user_id=user_id))

        if new_password != confirm_password:
            flash("New password and confirmation do not match.", "danger")
            return redirect(request.referrer or url_for("admin.users_show", user_id=user_id))

        User.update_password(user_id, new_password)
        flash("Student password has been reset successfully!", "success")
        return redirect(request.referrer or url_for("admin.users_show", user_id=user_id))

    @staticmethod
    def delete(user_id):
        student = User.find_by_id(user_id)
        if not student or student.get("role") != "student":
            flash("Invalid student account.", "danger")
            return redirect(url_for("admin.users_index"))

        User.delete(user_id)
        flash(f"Student '{student['full_name']}' has been deleted.", "warning")
        return redirect(url_for("admin.users_index"))
