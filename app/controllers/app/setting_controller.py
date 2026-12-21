"""
Student Setting Controller
--------------------------
Handles personal profile updates, academic study capacity configuration,
and password changes for authenticated students.
"""

from flask import render_template, request, redirect, url_for, session, flash, g
from app.models.user import User
from core import execute


class AppSettingController:
    """Controller managing student profile and academic preferences."""

    @staticmethod
    def profile():
        """Render and handle student profile and study habits update."""
        student = g.current_student

        if request.method == "POST":
            action = request.form.get("action", "")

            # ----------------------------------------------------
            # 1. Update Profile & Study Capacity Habits
            # ----------------------------------------------------
            if action == "update_profile":
                full_name = request.form.get("full_name", "").strip()
                email = request.form.get("email", "").strip().lower()
                preferred_timeslot = request.form.get("preferred_timeslot", "Evening")

                try:
                    preferred_daily_hours = float(request.form.get("preferred_daily_hours", 3.0))
                    session_duration_minutes = int(request.form.get("session_duration_minutes", 45))
                    max_daily_capacity_hours = float(request.form.get("max_daily_capacity_hours", 6.0))
                    pace_factor = float(request.form.get("pace_factor", 1.0))
                except ValueError:
                    flash("Numeric study capacity values are invalid. Please check your inputs.", "danger")
                    return redirect(url_for("app.profile"))

                if not full_name:
                    flash("Full name cannot be empty.", "danger")
                    return redirect(url_for("app.profile"))

                if not email or "@" not in email:
                    flash("A valid email address is required.", "danger")
                    return redirect(url_for("app.profile"))

                # Check if email changed and taken by another account
                existing_email_user = User.find_by_email(email)
                if existing_email_user and existing_email_user["id"] != student["id"]:
                    flash(f"The email '{email}' is already in use by another account.", "warning")
                    return redirect(url_for("app.profile"))

                # Update in SQLite
                sql = """
                UPDATE users
                SET full_name = :full_name,
                    email = :email,
                    preferred_daily_hours = :preferred_daily_hours,
                    preferred_timeslot = :preferred_timeslot,
                    session_duration_minutes = :session_duration_minutes,
                    max_daily_capacity_hours = :max_daily_capacity_hours,
                    pace_factor = :pace_factor,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = :id
                """
                params = {
                    "id": student["id"],
                    "full_name": full_name,
                    "email": email,
                    "preferred_daily_hours": preferred_daily_hours,
                    "preferred_timeslot": preferred_timeslot,
                    "session_duration_minutes": session_duration_minutes,
                    "max_daily_capacity_hours": max_daily_capacity_hours,
                    "pace_factor": pace_factor
                }
                execute(sql, params)

                # Update session name
                session["student_name"] = full_name

                flash("Your study habits and profile preferences have been updated successfully!", "success")
                return redirect(url_for("app.profile"))

            # ----------------------------------------------------
            # 2. Change Student Password
            # ----------------------------------------------------
            elif action == "change_password":
                current_password = request.form.get("current_password", "")
                new_password = request.form.get("new_password", "")
                confirm_password = request.form.get("confirm_password", "")

                if not current_password or not new_password:
                    flash("Please provide your current password and a new password.", "warning")
                    return redirect(url_for("app.profile"))

                # Verify current password
                auth_check = User.authenticate(student["username"], current_password)
                if not auth_check:
                    flash("Current password verification failed. Please check and try again.", "danger")
                    return redirect(url_for("app.profile"))

                if len(new_password) < 6:
                    flash("New password must be at least 6 characters long.", "danger")
                    return redirect(url_for("app.profile"))

                if new_password != confirm_password:
                    flash("New password and confirmation do not match.", "danger")
                    return redirect(url_for("app.profile"))

                # Update password hash in SQLite
                User.update_password(student["id"], new_password)

                flash("Password updated successfully! Your account credentials have been refreshed.", "success")
                return redirect(url_for("app.profile"))

        # Re-fetch latest student record for display
        latest_student = User.find_by_id(student["id"])
        return render_template("app/setting/profile.html", student=latest_student)
