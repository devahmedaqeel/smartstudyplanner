"""Student app controllers package."""
from app.controllers.app.auth_controller import AppAuthController
from app.controllers.app.dashboard_controller import AppDashboardController
from app.controllers.app.setting_controller import AppSettingController
from app.controllers.app.subject_controller import AppSubjectController
from app.controllers.app.task_controller import AppTaskController
from app.controllers.app.exam_controller import AppExamController
from app.controllers.app.session_controller import AppStudySessionController
from app.controllers.app.radar_controller import AppRadarController
from app.controllers.app.notification_controller import AppNotificationController
from app.controllers.app.advisor_controller import AppAdvisorController
from app.controllers.app.flashcard_controller import AppFlashcardController
from app.controllers.app.analytics_controller import AppAnalyticsController
from app.controllers.app.timetable_controller import AppTimetableController

__all__ = [
    "AppAuthController",
    "AppDashboardController",
    "AppSettingController",
    "AppSubjectController",
    "AppTaskController",
    "AppExamController",
    "AppStudySessionController",
    "AppRadarController",
    "AppNotificationController",
    "AppAdvisorController",
    "AppFlashcardController",
    "AppAnalyticsController",
    "AppTimetableController"
]
