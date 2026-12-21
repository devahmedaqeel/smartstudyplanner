from flask import Blueprint, redirect, url_for
from app.controllers.admin import (
    AdminAuthController,
    AdminDashboardController,
    AdminUserController,
    AdminSettingController
)
from app.middlewares.admin import admin_required

admin_bp = Blueprint("admin", __name__)


# Auth
@admin_bp.route("/")
def index():
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    return AdminAuthController.login()


@admin_bp.route("/logout")
def logout():
    return AdminAuthController.logout()


# Dashboard & Settings
@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    return AdminDashboardController.index()


@admin_bp.route("/profile", methods=["GET", "POST"])
@admin_required
def profile():
    return AdminDashboardController.profile()


@admin_bp.route("/settings", methods=["GET", "POST"])
@admin_required
def settings_index():
    return AdminSettingController.index()


# Students Management
@admin_bp.route("/users")
@admin_required
def users_index():
    return AdminUserController.index()


@admin_bp.route("/users/create", methods=["GET", "POST"])
@admin_required
def users_create():
    return AdminUserController.create()


@admin_bp.route("/users/<int:user_id>")
@admin_required
def users_show(user_id):
    return AdminUserController.show(user_id)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def users_edit(user_id):
    return AdminUserController.edit(user_id)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@admin_required
def users_toggle_status(user_id):
    return AdminUserController.toggle_status(user_id)


@admin_bp.route("/users/<int:user_id>/reset-password", methods=["POST"])
@admin_required
def users_reset_password(user_id):
    return AdminUserController.reset_password(user_id)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def users_delete(user_id):
    return AdminUserController.delete(user_id)
