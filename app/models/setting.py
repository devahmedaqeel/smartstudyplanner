"""
Setting Model
-------------
Manages global system settings with fixed generic fields:
- id: Primary Key
- title: Application / Platform Title
- description: Platform Tagline / Meta Description
- email: Platform Contact / Support Email
- address: Physical Campus / Department Address
- status: System Operational Status (1 = Active/Online, 0 = Maintenance)
- created_at: Creation timestamp
- updated_at: Last update timestamp

Uses raw SQL queries for simplicity and undergraduate viva defense.
"""

from core import query, query_one, execute


class Setting:
    """Model representing global application settings."""

    DEFAULT_SETTINGS = {
        "title": "Smart Study Planner",
        "description": "AI-Powered Study Planning and Exam Readiness Radar System",
        "email": "support@smartstudy.com",
        "address": "Department of Software Engineering, Academic Block A",
        "status": 1
    }

    @staticmethod
    def get():
        """
        Fetch the active global settings.
        If no settings record exists yet, automatically seeds and returns the default settings.
        """
        setting = query_one("SELECT * FROM settings ORDER BY id ASC LIMIT 1")
        if not setting:
            Setting.seed_default()
            setting = query_one("SELECT * FROM settings ORDER BY id ASC LIMIT 1")
        return setting or Setting.DEFAULT_SETTINGS

    @staticmethod
    def seed_default():
        """Seeds the initial default configuration row into the settings table."""
        sql = """
        INSERT INTO settings (title, description, email, address, status, created_at, updated_at)
        VALUES (:title, :description, :email, :address, :status, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """
        execute(sql, Setting.DEFAULT_SETTINGS)

    @staticmethod
    def update(title, description, email, address, status=1):
        """
        Update the primary global settings row.
        Ensures a record exists and updates it.
        """
        current = Setting.get()
        setting_id = current.get("id", 1)

        sql = """
        UPDATE settings
        SET title = :title,
            description = :description,
            email = :email,
            address = :address,
            status = :status,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = :id
        """
        params = {
            "id": setting_id,
            "title": title.strip() if title else Setting.DEFAULT_SETTINGS["title"],
            "description": description.strip() if description else "",
            "email": email.strip() if email else Setting.DEFAULT_SETTINGS["email"],
            "address": address.strip() if address else "",
            "status": int(status)
        }
        execute(sql, params)
        return Setting.get()
