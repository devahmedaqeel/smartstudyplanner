"""
Application Configuration
-------------------------
Simple, readable settings for the Flask application.
Environment variables can override defaults using python-dotenv.
"""

import os
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()


# Base directory of the project
basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class with student-friendly defaults."""
    
    # Secret key for session security and CSRF protection
    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-study-planner-secret-key-2026")
    
    # Enable debug mode for development
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")

    # Database Configuration
    # Defaults to local SQLite file in the database/ folder.
    # Can be overridden by setting DATABASE_URL in .env (e.g. for PostgreSQL or MySQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(basedir, 'database', 'smart_study_planner.db')}"
    )
    # Disable event system modification overhead
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # OpenAI API Configuration (Optional)
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    # Google Gemini API Configuration (Optional, takes priority over OpenAI)
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
