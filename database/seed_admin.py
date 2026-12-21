"""
Admin User Seeder
-----------------
Seeds a default administrator account into the SQLite database for local development and FYP defense.
"""

from app.models.user import User
from core import query_one


def seed_default_admin():
    """Ensure the default administrator exists in the database."""
    admin = query_one("SELECT * FROM users WHERE role = 'admin' LIMIT 1")
    if not admin:
        print("Creating default admin account (admin@smartstudy.com / admin123) ...")
        User.create(
            username="admin",
            email="admin@smartstudy.com",
            password="admin123",
            full_name="System Administrator",
            role="admin",
            preferred_daily_hours=4.0,
            preferred_timeslot="Morning",
            session_duration_minutes=60,
            pace_factor=1.0,
            max_daily_capacity_hours=8.0
        )
        print("[SUCCESS] Default administrator seeded successfully.")
    else:
        print(f"[INFO] Admin user already exists: {admin['email']}")


if __name__ == "__main__":
    from run import create_app
    app = create_app()
    with app.app_context():
        seed_default_admin()
