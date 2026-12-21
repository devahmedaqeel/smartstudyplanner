"""
Student Authentication Guard Middleware
---------------------------------------
Restricts student endpoints (/app/*) to authenticated users with 'student' role.
Suspended accounts (status = 0) are blocked from accessing the system.
"""

from functools import wraps
from flask import session, redirect, url_for, flash, g
from app.models.user import User


def student_required(f):
    """
    Decorator that ensures the current user is logged in with a 'student' role.
    If not logged in, redirects to the student login page with a notification.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        student_id = session.get("student_id")

        if not student_id:
            flash("Please sign in to access your student dashboard.", "warning")
            return redirect(url_for("app.login"))

        student_user = User.find_by_id(student_id)
        if not student_user or student_user.get("role") != "student":
            session.pop("student_id", None)
            session.pop("student_name", None)
            flash("Access denied. A valid student account is required.", "danger")
            return redirect(url_for("app.login"))

        if student_user.get("status") != 1:
            session.pop("student_id", None)
            session.pop("student_name", None)
            flash("Your student account is currently suspended. Please contact the administrator.", "danger")
            return redirect(url_for("app.login"))

        # Inject current student object into Flask's g for easy access in views and controllers
        g.current_student = student_user
        return f(*args, **kwargs)

    return decorated_function
