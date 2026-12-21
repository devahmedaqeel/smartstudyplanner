"""
Application Entry Point (Smart Study Planner)
--------------------------------------------
Initializes, configures, and starts the Flask application.
All setup logic consolidated in one root file.
"""

import os
from flask import Flask
from config import Config
from core import db

# Base project directory
root_dir = os.path.abspath(os.path.dirname(__file__))


def create_app(config_class=Config):
    """
    Application factory function.
    Configures Flask with Laravel-style directories:
    - Templates: resources/views/
    - Static Assets: public/
    - Routes: routes/
    - Database: database/
    """
    app = Flask(
        __name__,
        template_folder=os.path.join(root_dir, "resources", "views"),
        static_folder=os.path.join(root_dir, "public"),
        static_url_path="/static",
    )
    app.config.from_object(config_class)

    # Initialize database extension
    db.init_app(app)

    # Import models
    from app import models  # noqa: F401

    # Register blueprints (landing, app, admin, common)
    from routes import landing_bp, app_bp, admin_bp
    app.register_blueprint(landing_bp)
    app.register_blueprint(app_bp, url_prefix="/app")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Global context processor: Injects generic settings and student notifications into all views
    @app.context_processor
    def inject_global_context():
        from flask import session
        from app.models.setting import Setting
        from app.models.notification import Notification

        ctx = {}
        try:
            ctx["settings"] = Setting.get()
        except Exception:
            ctx["settings"] = Setting.DEFAULT_SETTINGS

        student_id = session.get("student_id")
        if student_id:
            try:
                from app.models.subject import Subject
                Notification.generate_system_alerts(student_id)
                ctx["unread_notifications_count"] = Notification.count_unread(student_id)
                ctx["recent_notifications"] = Notification.get_by_user(student_id, limit=5)
                ctx["enrolled_subjects"] = Subject.get_by_user(student_id, status=1)
            except Exception:
                ctx["unread_notifications_count"] = 0
                ctx["recent_notifications"] = []
                ctx["enrolled_subjects"] = []
        else:
            ctx["unread_notifications_count"] = 0
            ctx["recent_notifications"] = []
            ctx["enrolled_subjects"] = []

        return ctx

    return app


# Create the application instance
app = create_app()

if __name__ == "__main__":
    import socket
    # Clear message if another program (or a second copy of this app) already uses port 5000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if probe.connect_ex(("127.0.0.1", 5000)) == 0:
            print("ERROR: Port 5000 is already in use. The app may already be running:")
            print("       open http://127.0.0.1:5000 or close the other window first.")
            raise SystemExit(1)

    from app.services.common.ai_service import AIService
    print(f"AI mode: {AIService.get_mode_label()}")
    print("Starting Smart Study Planner on http://127.0.0.1:5000 ...")
    print("Open http://127.0.0.1:5000 in your browser. Press CTRL+C in this terminal to stop.")
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", False), use_reloader=False)

