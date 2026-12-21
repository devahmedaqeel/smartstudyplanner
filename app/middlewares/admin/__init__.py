"""Admin middlewares."""
from app.middlewares.admin.auth_guard import admin_required

__all__ = ["admin_required"]
