"""
Models Package
--------------
Exports all models so they can be imported directly:
    from app.models import User, Subject, Exam, Task, ...
"""

from app.models.user import User
from app.models.subject import Subject
from app.models.exam import Exam
from app.models.task import Task
from app.models.study_session import StudySession
from app.models.risk_assessment import RiskAssessment
from app.models.recovery_plan import RecoveryPlan
from app.models.notification import Notification
from app.models.setting import Setting

__all__ = [
    "User",
    "Subject",
    "Exam",
    "Task",
    "StudySession",
    "RiskAssessment",
    "RecoveryPlan",
    "Notification",
    "Setting",
]


