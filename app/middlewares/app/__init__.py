"""Student application middlewares."""
from app.middlewares.app.auth_guard import student_required

__all__ = ["student_required"]
