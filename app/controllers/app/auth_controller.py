from flask import render_template, request, redirect, url_for, session, flash
from app.models.user import User


class AppAuthController:

    @staticmethod
    def login():
        if session.get("student_id"):
            return redirect(url_for("app.dashboard"))

        if request.method == "POST":
            identity = request.form.get("identity", "").strip()
            password = request.form.get("password", "")

            if not identity or not password:
                flash("Please enter both your email/username and password.", "warning")
                return render_template("app/auth/login.html", identity=identity)

            user = User.authenticate(identity, password)

            if not user:
                flash("Invalid username/email or password.", "danger")
                return render_template("app/auth/login.html", identity=identity)

            if user.get("role") != "student":
                flash("Access denied. This portal is for enrolled students only. Please use the Admin Portal.", "danger")
                return render_template("app/auth/login.html", identity=identity)

            if user.get("status") != 1:
                flash("Your student account is currently suspended. Please contact the administrator.", "danger")
                return render_template("app/auth/login.html", identity=identity)

            session["student_id"] = user["id"]
            session["student_name"] = user["full_name"]
            session["student_username"] = user["username"]

            flash(f"Welcome back, {user['full_name']}! Ready for today's study goals?", "success")
            return redirect(url_for("app.dashboard"))

        return render_template("app/auth/login.html")

    @staticmethod
    def register():
        if session.get("student_id"):
            return redirect(url_for("app.dashboard"))

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            username = request.form.get("username", "").strip().lower()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            preferred_timeslot = request.form.get("preferred_timeslot", "Evening")
            try:
                preferred_daily_hours = float(request.form.get("preferred_daily_hours", 3.0))
                session_duration_minutes = int(request.form.get("session_duration_minutes", 45))
                max_daily_capacity_hours = float(request.form.get("max_daily_capacity_hours", 6.0))
            except ValueError:
                preferred_daily_hours = 3.0
                session_duration_minutes = 45
                max_daily_capacity_hours = 6.0

            if not full_name or not username or not email or not password:
                flash("All required registration fields must be filled.", "danger")
                return render_template("app/auth/register.html", form=request.form)

            if "@" not in email:
                flash("Please enter a valid email address.", "danger")
                return render_template("app/auth/register.html", form=request.form)

            if len(password) < 6:
                flash("Password must be at least 6 characters long.", "danger")
                return render_template("app/auth/register.html", form=request.form)

            if password != confirm_password:
                flash("Passwords do not match. Please re-enter.", "danger")
                return render_template("app/auth/register.html", form=request.form)

            if User.find_by_username(username):
                flash(f"Username '@{username}' is already taken. Please choose another.", "warning")
                return render_template("app/auth/register.html", form=request.form)

            if User.find_by_email(email):
                flash(f"Email '{email}' is already registered. Please sign in instead.", "warning")
                return render_template("app/auth/register.html", form=request.form)

            new_id = User.create(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                role="student",
                preferred_daily_hours=preferred_daily_hours,
                preferred_timeslot=preferred_timeslot,
                session_duration_minutes=session_duration_minutes,
                pace_factor=1.0,
                max_daily_capacity_hours=max_daily_capacity_hours
            )

            session["student_id"] = new_id
            session["student_name"] = full_name
            session["student_username"] = username

            flash(f"Registration successful! Welcome to your Smart Study Planner, {full_name}!", "success")
            return redirect(url_for("app.dashboard"))

        return render_template("app/auth/register.html")

    @staticmethod
    def logout():
        session.pop("student_id", None)
        session.pop("student_name", None)
        session.pop("student_username", None)
        flash("You have been signed out successfully.", "info")
        return redirect(url_for("app.login"))
