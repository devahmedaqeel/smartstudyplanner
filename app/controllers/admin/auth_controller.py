from flask import render_template, request, redirect, url_for, session, flash
from app.models.user import User


class AdminAuthController:

    @staticmethod
    def login():
        admin_id = session.get("admin_id")
        if admin_id:
            admin_user = User.find_by_id(admin_id)
            if admin_user and admin_user.get("role") == "admin":
                return redirect(url_for("admin.dashboard"))

        if request.method == "POST":
            identity = request.form.get("identity", "").strip()
            password = request.form.get("password", "")

            if not identity or not password:
                flash("Please provide both email/username and password.", "danger")
                return render_template("admin/auth/login.html", identity=identity)

            user = User.find_by_email(identity) or User.find_by_username(identity)

            if not user or not User.check_password(user["password_hash"], password):
                flash("Invalid credentials. Please verify your login details.", "danger")
                return render_template("admin/auth/login.html", identity=identity)

            if user.get("role") != "admin":
                flash("Access denied. Only system administrators can access this portal.", "danger")
                return render_template("admin/auth/login.html", identity=identity)

            if user.get("status") != 1:
                flash("This administrative account has been deactivated.", "danger")
                return render_template("admin/auth/login.html", identity=identity)

            session.permanent = bool(request.form.get("remember_me"))
            session["admin_id"] = user["id"]
            session["admin_name"] = user["full_name"]
            session["admin_email"] = user["email"]
            session["admin_role"] = user["role"]

            flash(f"Welcome back, {user['full_name']}! Signed in successfully.", "success")
            return redirect(url_for("admin.dashboard"))

        return render_template("admin/auth/login.html")

    @staticmethod
    def logout():
        session.pop("admin_id", None)
        session.pop("admin_name", None)
        session.pop("admin_email", None)
        session.pop("admin_role", None)

        flash("You have been signed out of the admin portal.", "info")
        return redirect(url_for("admin.login"))
