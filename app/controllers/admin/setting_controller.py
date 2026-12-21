"""
Admin Setting Controller
------------------------
Handles global system configuration: site title, description, contact email, address, and status.
"""

import os
from flask import render_template, request, redirect, url_for, flash
from app.models.setting import Setting
from app.services.common.ai_service import AIService
from config import basedir


class AdminSettingController:
    """Controller for managing global platform settings in the Admin portal."""

    @staticmethod
    def index():
        """Render general settings form (GET) or update platform settings (POST)."""
        current_settings = Setting.get()
        # SECURITY: the real key is never sent to the browser, only whether one is saved
        current_api_key = None
        openai_key_saved = bool(AIService.get_openai_key())
        ai_available = AIService.is_available()
        ai_mode_label = AIService.get_mode_label()

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            email = request.form.get("email", "").strip()
            address = request.form.get("address", "").strip()
            status = int(request.form.get("status", 1))
            openai_key = request.form.get("openai_api_key", "").strip()

            if not title:
                flash("Platform title is required.", "danger")
                return render_template("admin/setting/general.html", current_settings=current_settings, current_api_key=current_api_key, ai_available=ai_available, openai_key_saved=openai_key_saved, ai_mode_label=ai_mode_label)

            if not email or "@" not in email:
                flash("A valid contact email address is required.", "danger")
                return render_template("admin/setting/general.html", current_settings=current_settings, current_api_key=current_api_key, ai_available=ai_available, openai_key_saved=openai_key_saved, ai_mode_label=ai_mode_label)

            # Update settings via Setting model
            Setting.update(
                title=title,
                description=description,
                email=email,
                address=address,
                status=status
            )

            # Update the developer OpenAI key only when the admin typed a new one
            # (blank = keep the saved key) or ticked "remove saved key".
            remove_key = request.form.get("remove_openai_key") == "1"
            if remove_key:
                openai_key = ""
            elif not openai_key:
                flash("General system settings updated successfully!", "success")
                return redirect(url_for("admin.settings_index"))

            os.environ["OPENAI_API_KEY"] = openai_key
            try:
                env_path = os.path.join(basedir, ".env")
                env_lines = []
                key_found = False
                if os.path.exists(env_path):
                    with open(env_path, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.startswith("OPENAI_API_KEY="):
                                env_lines.append(f"OPENAI_API_KEY={openai_key}\n")
                                key_found = True
                            else:
                                env_lines.append(line)
                if not key_found:
                    env_lines.append(f"OPENAI_API_KEY={openai_key}\n")
                with open(env_path, "w", encoding="utf-8") as f:
                    f.writelines(env_lines)
            except Exception as e:
                print(f"[AdminSettingController] Could not persist .env: {e}")

            flash("General system settings and AI configuration updated successfully!", "success")
            return redirect(url_for("admin.settings_index"))

        return render_template(
            "admin/setting/general.html",
            current_settings=current_settings,
            current_api_key=current_api_key,
            ai_available=ai_available,
            openai_key_saved=openai_key_saved,
            ai_mode_label=ai_mode_label
        )
