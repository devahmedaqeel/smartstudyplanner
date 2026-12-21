from flask import render_template, request, redirect, url_for, flash, g
from app.models.notification import Notification


class AppNotificationController:

    @staticmethod
    def index():
        student = g.current_student
        student_id = student["id"]

        Notification.generate_system_alerts(student_id)

        filter_tab = request.args.get("tab", "all").strip().lower()
        type_filter = request.args.get("type", "").strip()

        unread_only = (filter_tab == "unread")
        selected_type = type_filter if type_filter else None

        notifications = Notification.get_by_user(
            user_id=student_id,
            unread_only=unread_only,
            notification_type=selected_type,
            limit=50
        )

        unread_count = Notification.count_unread(student_id)
        all_notifications = Notification.get_by_user(user_id=student_id, limit=100)
        total_count = len(all_notifications)

        return render_template(
            "app/notifications/index.html",
            student=student,
            notifications=notifications,
            filter_tab=filter_tab,
            type_filter=type_filter,
            unread_count=unread_count,
            total_count=total_count,
            notification_types=Notification.TYPE_META
        )

    @staticmethod
    def mark_as_read(notification_id):
        student_id = g.current_student["id"]
        notif = Notification.find_by_id(notification_id, student_id)
        if notif:
            Notification.mark_as_read(notification_id, student_id)
            flash("Notification marked as read.", "success")
            follow = request.args.get("follow", "0")
            if follow == "1" and notif.get("link"):
                return redirect(notif["link"])
        return redirect(request.referrer or url_for("app.notifications_index"))

    @staticmethod
    def mark_all_read():
        student_id = g.current_student["id"]
        Notification.mark_all_read(student_id)
        flash("All notifications marked as read.", "success")
        return redirect(url_for("app.notifications_index"))

    @staticmethod
    def delete(notification_id):
        student_id = g.current_student["id"]
        Notification.delete(notification_id, student_id)
        flash("Notification dismissed.", "info")
        return redirect(request.referrer or url_for("app.notifications_index"))

    @staticmethod
    def clear_all():
        student_id = g.current_student["id"]
        Notification.clear_all(student_id)
        flash("All notifications cleared.", "info")
        return redirect(url_for("app.notifications_index"))
