from flask import render_template, request, redirect, url_for, session, flash, g
from app.models.user import User
from core import query, query_one


class AdminDashboardController:

    @staticmethod
    def index():
        admin = g.current_admin

        student_count = query_one("SELECT COUNT(*) as c FROM users WHERE role = 'student'")
        active_student_count = query_one("SELECT COUNT(*) as c FROM users WHERE role = 'student' AND status = 1")
        inactive_student_count = query_one("SELECT COUNT(*) as c FROM users WHERE role = 'student' AND status = 0")
        admin_count = query_one("SELECT COUNT(*) as c FROM users WHERE role = 'admin'")

        stats = {
            "total_students": student_count["c"] if student_count else 0,
            "active_students": active_student_count["c"] if active_student_count else 0,
            "inactive_students": inactive_student_count["c"] if inactive_student_count else 0,
            "total_admins": admin_count["c"] if admin_count else 0,
        }

        recent_students = query("SELECT * FROM users WHERE role = 'student' ORDER BY id DESC LIMIT 15")

        return render_template(
            "admin/dashboard/index.html",
            admin=admin,
            stats=stats,
            recent_students=recent_students
        )

    @staticmethod
    def profile():
        admin = g.current_admin
        admin_id = admin["id"]

        if request.method == "POST":
            action = request.form.get("action")

            if action == "update_profile":
                full_name = request.form.get("full_name", "").strip()
                username = request.form.get("username", "").strip()
                email = request.form.get("email", "").strip()

                if not full_name or not username or not email:
                    flash("Full name, username, and email are required fields.", "danger")
                    return redirect(url_for("admin.profile"))

                existing_email = query_one("SELECT id FROM users WHERE email = :email AND id != :id", {"email": email, "id": admin_id})
                if existing_email:
                    flash("Email address is already in use by another account.", "danger")
                    return redirect(url_for("admin.profile"))

                existing_user = query_one("SELECT id FROM users WHERE username = :username AND id != :id", {"username": username, "id": admin_id})
                if existing_user:
                    flash("Username is already taken by another account.", "danger")
                    return redirect(url_for("admin.profile"))

                User.update_profile(admin_id, full_name, email, username)

                session["admin_name"] = full_name
                session["admin_email"] = email

                flash("Profile details updated successfully!", "success")
                return redirect(url_for("admin.profile"))

            elif action == "update_password":
                current_password = request.form.get("current_password", "")
                new_password = request.form.get("new_password", "")
                confirm_password = request.form.get("confirm_password", "")

                fresh_admin = User.find_by_id(admin_id)
                if not User.check_password(fresh_admin["password_hash"], current_password):
                    flash("Incorrect current password.", "danger")
                    return redirect(url_for("admin.profile"))

                if len(new_password) < 6:
                    flash("New password must be at least 6 characters long.", "danger")
                    return redirect(url_for("admin.profile"))

                if new_password != confirm_password:
                    flash("New password and confirmation do not match.", "danger")
                    return redirect(url_for("admin.profile"))

                User.update_password(admin_id, new_password)
                flash("Password updated successfully! Please keep it secure.", "success")
                return redirect(url_for("admin.profile"))

        return render_template("admin/setting/profile.html", admin=admin)
