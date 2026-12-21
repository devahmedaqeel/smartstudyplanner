"""
Admin Authentication Guard Middleware
-------------------------------------
Restricts protected admin endpoints to authenticated users with 'admin' role.
"""

from functools import wraps
from flask import session, redirect, url_for, flash, g
from app.models.user import User


def admin_required(f):
    """
    Decorator that ensures the current user is logged in with an 'admin' role.
    If not logged in, redirects to the admin login page with an alert.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        admin_id = session.get("admin_id")
        
        if not admin_id:
            flash("Please sign in to access the admin portal.", "warning")
            return redirect(url_for("admin.login"))

        admin_user = User.find_by_id(admin_id)
        if not admin_user or admin_user.get("role") != "admin" or admin_user.get("status") != 1:
            session.clear()
            flash("Access denied. Admin privileges required.", "danger")
            return redirect(url_for("admin.login"))

        # Store in flask g for easy controller/view access
        g.current_admin = admin_user
        return f(*args, **kwargs)

    return decorated_function
