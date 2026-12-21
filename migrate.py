"""
Laravel-Style Database Migration Runner
=======================================
Simple, friendly CLI migration manager for undergraduate viva & presentations.

Usage:
    python migrate.py           # Run up() to create all database tables
    python migrate.py rollback  # Run down() to drop all database tables
    python migrate.py fresh     # Drop all tables and recreate them fresh
    python migrate.py status    # Check status of database tables and row counts
"""

import sys
from sqlalchemy import inspect
from run import create_app
from core import db
from database.migrations.create_study_planner_tables import up, down
from database.seed_admin import seed_default_admin
from app.models.setting import Setting


def run_migrate():
    """Runs pending migrations (up)."""
    print("\n=======================================================")
    print(" Smart Study Planner - Database Migration (up)")
    print("=======================================================")
    app = create_app()
    with app.app_context():
        up()
        Setting.get()
    print("\n[SUCCESS] All tables migrated successfully!\n")


def run_rollback():
    """Rolls back migrations (down)."""
    print("\n=======================================================")
    print(" Smart Study Planner - Database Rollback (down)")
    print("=======================================================")
    app = create_app()
    with app.app_context():
        down()
    print("\n[SUCCESS] All tables rolled back successfully!\n")


def run_fresh():
    """Drops everything and runs migration fresh."""
    print("\n=======================================================")
    print(" Smart Study Planner - Fresh Database Rebuild (fresh)")
    print("=======================================================")
    app = create_app()
    with app.app_context():
        print("[1/3] Rolling back existing tables...")
        down()
        print("\n[2/3] Migrating fresh tables...")
        up()
        print("\n[3/3] Seeding initial admin and settings...")
        seed_default_admin()
        Setting.get()
    print("\n[SUCCESS] Database rebuilt fresh successfully!\n")


def run_seed():
    """Seeds default accounts and settings into the database."""
    print("\n=======================================================")
    print(" Smart Study Planner - Database Seeder (seed)")
    print("=======================================================")
    app = create_app()
    with app.app_context():
        seed_default_admin()
        Setting.get()
    print("\n[SUCCESS] Database seeded successfully!\n")


def run_status():
    """Shows table status and count of records."""
    print("\n=======================================================")
    print(" Smart Study Planner - Database Status")
    print("=======================================================")
    app = create_app()
    with app.app_context():
        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()
        if not existing_tables:
            print("No tables found in database. Run `python migrate.py` to create them.")
        else:
            print(f"Found {len(existing_tables)} table(s) in database:")
            for t in sorted(existing_tables):
                count_res = db.session.execute(db.text(f"SELECT COUNT(*) FROM {t}")).scalar()
                print(f"  * {t:<20} : {count_res} record(s)")
    print("=======================================================\n")


if __name__ == "__main__":
    action = sys.argv[1].lower() if len(sys.argv) > 1 else "up"

    if action in ("up", "migrate"):
        run_migrate()
    elif action in ("rollback", "down"):
        run_rollback()
    elif action in ("fresh", "refresh"):
        run_fresh()
    elif action in ("seed", "seeder"):
        run_seed()
    elif action in ("demo", "fyp"):
        from database.seeds.fyp_demo_seeder import run_fyp_demo_seeder
        run_fyp_demo_seeder()
    elif action in ("status", "check"):
        run_status()
    else:
        print(f"\nUnknown command: '{action}'")
        print("Available commands:")
        print("  python migrate.py           -> Create tables (up)")
        print("  python migrate.py rollback  -> Drop tables (down)")
        print("  python migrate.py fresh     -> Drop & recreate tables + seed")
        print("  python migrate.py seed      -> Seed default admin user")
        print("  python migrate.py demo      -> Seed FYP defense presentation student (demo_student)")
        print("  python migrate.py status    -> View table list & counts\n")

