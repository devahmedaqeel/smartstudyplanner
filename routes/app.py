from flask import Blueprint, redirect, url_for, session
from app.controllers.app import (
    AppAuthController,
    AppDashboardController,
    AppSettingController,
    AppSubjectController,
    AppTaskController,
    AppExamController,
    AppStudySessionController,
    AppRadarController,
    AppNotificationController,
    AppAdvisorController,
    AppFlashcardController,
    AppAnalyticsController,
    AppTimetableController
)
from app.middlewares.app import student_required

app_bp = Blueprint("app", __name__)


# Auth
@app_bp.route("/")
def index():
    if session.get("student_id"):
        return redirect(url_for("app.dashboard"))
    return redirect(url_for("app.login"))


@app_bp.route("/login", methods=["GET", "POST"])
def login():
    return AppAuthController.login()


@app_bp.route("/register", methods=["GET", "POST"])
def register():
    return AppAuthController.register()


@app_bp.route("/logout")
def logout():
    return AppAuthController.logout()


# Dashboard
@app_bp.route("/dashboard")
@student_required
def dashboard():
    return AppDashboardController.index()


# Profile & Settings
@app_bp.route("/profile", methods=["GET", "POST"])
@student_required
def profile():
    return AppSettingController.profile()


# Subjects
@app_bp.route("/subjects")
@student_required
def subjects_index():
    return AppSubjectController.index()


@app_bp.route("/subjects/create", methods=["GET", "POST"])
@student_required
def subjects_create():
    return AppSubjectController.create()


@app_bp.route("/subjects/<int:subject_id>")
@student_required
def subjects_show(subject_id):
    return AppSubjectController.show(subject_id)


@app_bp.route("/subjects/<int:subject_id>/edit", methods=["GET", "POST"])
@student_required
def subjects_edit(subject_id):
    return AppSubjectController.edit(subject_id)


@app_bp.route("/subjects/<int:subject_id>/toggle-status", methods=["POST"])
@student_required
def subjects_toggle_status(subject_id):
    return AppSubjectController.toggle_status(subject_id)


@app_bp.route("/subjects/<int:subject_id>/delete", methods=["POST"])
@student_required
def subjects_delete(subject_id):
    return AppSubjectController.delete(subject_id)


# Tasks & Topics
@app_bp.route("/tasks")
@student_required
def tasks_index():
    return AppTaskController.index()


@app_bp.route("/tasks/create", methods=["GET", "POST"])
@student_required
def tasks_create():
    return AppTaskController.create()


@app_bp.route("/tasks/<int:task_id>")
@student_required
def tasks_show(task_id):
    return AppTaskController.show(task_id)


@app_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@student_required
def tasks_edit(task_id):
    return AppTaskController.edit(task_id)


@app_bp.route("/tasks/<int:task_id>/status", methods=["POST"])
@student_required
def tasks_update_status(task_id):
    return AppTaskController.update_status(task_id)


@app_bp.route("/tasks/<int:task_id>/confidence", methods=["POST"])
@student_required
def tasks_update_confidence(task_id):
    return AppTaskController.update_confidence(task_id)


@app_bp.route("/tasks/<int:task_id>/revision", methods=["POST"])
@student_required
def tasks_record_revision(task_id):
    return AppTaskController.record_revision(task_id)


@app_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@student_required
def tasks_delete(task_id):
    return AppTaskController.delete(task_id)


# Exams
@app_bp.route("/exams")
@student_required
def exams_index():
    return AppExamController.index()


@app_bp.route("/exams/create", methods=["GET", "POST"])
@student_required
def exams_create():
    return AppExamController.create()


@app_bp.route("/exams/<int:exam_id>")
@student_required
def exams_show(exam_id):
    return AppExamController.show(exam_id)


@app_bp.route("/exams/<int:exam_id>/edit", methods=["GET", "POST"])
@student_required
def exams_edit(exam_id):
    return AppExamController.edit(exam_id)


@app_bp.route("/exams/<int:exam_id>/link-topics", methods=["POST"])
@student_required
def exams_link_topics(exam_id):
    return AppExamController.link_topics(exam_id)


@app_bp.route("/exams/<int:exam_id>/delete", methods=["POST"])
@student_required
def exams_delete(exam_id):
    return AppExamController.delete(exam_id)


# Study Sessions
@app_bp.route("/sessions")
@student_required
def sessions_index():
    return AppStudySessionController.index()


@app_bp.route("/sessions/create", methods=["GET", "POST"])
@student_required
def sessions_create():
    return AppStudySessionController.create()


@app_bp.route("/sessions/quick-log", methods=["GET", "POST"])
@student_required
def sessions_quick_log():
    return AppStudySessionController.quick_log()


@app_bp.route("/sessions/<int:session_id>/log", methods=["GET", "POST"])
@student_required
def sessions_log(session_id):
    return AppStudySessionController.log(session_id)


@app_bp.route("/sessions/<int:session_id>/edit", methods=["GET", "POST"])
@student_required
def sessions_edit(session_id):
    return AppStudySessionController.edit(session_id)


@app_bp.route("/sessions/<int:session_id>/missed", methods=["POST"])
@student_required
def sessions_mark_missed(session_id):
    return AppStudySessionController.mark_missed(session_id)


@app_bp.route("/sessions/<int:session_id>/delete", methods=["POST"])
@student_required
def sessions_delete(session_id):
    return AppStudySessionController.delete(session_id)


# Risk & Readiness Radar
@app_bp.route("/radar")
@student_required
def radar_index():
    return AppRadarController.index()


@app_bp.route("/radar/evaluate/<int:exam_id>")
@student_required
def radar_evaluate(exam_id):
    return AppRadarController.evaluate(exam_id)


@app_bp.route("/radar/assessment/<int:assessment_id>")
@student_required
def radar_show(assessment_id):
    return AppRadarController.show(assessment_id)


@app_bp.route("/radar/recovery/<int:exam_id>/generate")
@student_required
def radar_generate_recovery(exam_id):
    return AppRadarController.generate_recovery(exam_id)


@app_bp.route("/radar/recovery/plan/<int:plan_id>")
@student_required
def radar_plan_show(plan_id):
    return AppRadarController.plan_show(plan_id)


@app_bp.route("/radar/recovery/plan/<int:plan_id>/adopt", methods=["POST"])
@student_required
def radar_adopt_plan(plan_id):
    return AppRadarController.adopt_plan(plan_id)


@app_bp.route("/radar/recovery/plan/<int:plan_id>/reject", methods=["POST"])
@student_required
def radar_reject_plan(plan_id):
    return AppRadarController.reject_plan(plan_id)


# Notifications
@app_bp.route("/notifications")
@student_required
def notifications_index():
    return AppNotificationController.index()


@app_bp.route("/notifications/<int:notification_id>/read", methods=["POST", "GET"])
@student_required
def notifications_mark_read(notification_id):
    return AppNotificationController.mark_as_read(notification_id)


@app_bp.route("/notifications/mark-all-read", methods=["POST", "GET"])
@student_required
def notifications_mark_all_read():
    return AppNotificationController.mark_all_read()


@app_bp.route("/notifications/<int:notification_id>/delete", methods=["POST"])
@student_required
def notifications_delete(notification_id):
    return AppNotificationController.delete(notification_id)


@app_bp.route("/notifications/clear-all", methods=["POST"])
@student_required
def notifications_clear_all():
    return AppNotificationController.clear_all()


# StudyBuddy AI Academic Advisor Copilot
@app_bp.route("/advisor")
@student_required
def advisor_index():
    return AppAdvisorController.index()


@app_bp.route("/advisor/chat", methods=["POST"])
@student_required
def advisor_chat():
    return AppAdvisorController.chat()


@app_bp.route("/advisor/clear", methods=["POST"])
@student_required
def advisor_clear():
    return AppAdvisorController.clear()


# Active Recall Flashcards & Spaced Repetition
@app_bp.route("/flashcards")
@student_required
def flashcards_index():
    return AppFlashcardController.index()


@app_bp.route("/flashcards/create", methods=["POST"])
@student_required
def flashcards_create():
    return AppFlashcardController.create()


@app_bp.route("/flashcards/<int:card_id>/review", methods=["POST"])
@student_required
def flashcards_review(card_id):
    return AppFlashcardController.review(card_id)


@app_bp.route("/flashcards/generate-from-topics", methods=["POST"])
@student_required
def flashcards_generate():
    return AppFlashcardController.generate_from_topics()


@app_bp.route("/flashcards/<int:card_id>/delete", methods=["POST"])
@student_required
def flashcards_delete(card_id):
    return AppFlashcardController.delete(card_id)


# Visual Analytics & Productivity Insights
@app_bp.route("/analytics")
@student_required
def analytics_index():
    return AppAnalyticsController.index()


# Weekly Visual Timetable & Study Schedule Grid
@app_bp.route("/timetable")
@student_required
def timetable_index():
    return AppTimetableController.index()
