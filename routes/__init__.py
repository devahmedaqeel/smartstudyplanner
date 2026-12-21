"""
- landing_bp (Public Landing Frontend)
- app_bp (Student Application)
- admin_bp (Admin Panel)
"""

from routes.landing import landing_bp
from routes.app import app_bp
from routes.admin import admin_bp

__all__ = ["landing_bp", "app_bp", "admin_bp"]
