"""
Application Configuration
-------------------------
Simple, readable settings for the Flask application.

Settings are read from real environment variables first, then from the .env
file in the project folder (holds the Gemini API key; ignored by git).
"""

import os
import secrets
from dotenv import load_dotenv


# Base directory of the project
basedir = os.path.abspath(os.path.dirname(__file__))

# Load the .env file from the project folder (existing environment variables are not overwritten)
load_dotenv(os.path.join(basedir, ".env"))


def load_or_create_secret_key():
    """
    Return the secret key used to sign login cookies.
    If SECRET_KEY is not set, a random key is created once and saved in
    instance/secret_key.txt, so every installation gets its own private key
    (a key published on GitHub would let anyone fake a login cookie).
    """
    key = os.environ.get("SECRET_KEY", "").strip()
    if key:
        return key
    instance_dir = os.path.join(basedir, "instance")
    key_file = os.path.join(instance_dir, "secret_key.txt")
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as f:
            saved = f.read().strip()
            if saved:
                return saved
    os.makedirs(instance_dir, exist_ok=True)
    new_key = secrets.token_hex(32)
    with open(key_file, "w", encoding="utf-8") as f:
        f.write(new_key)
    return new_key


class Config:
    """Base configuration class with student-friendly defaults."""

    # Secret key for session security (auto-generated per installation if not set)
    SECRET_KEY = load_or_create_secret_key()

    # Debug mode only when FLASK_DEBUG=True is set (developer .env). Off for clients.
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    # Reject request bodies larger than 2 MB (protects against huge form posts)
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    # Database Configuration
    # Defaults to local SQLite file in the database/ folder.
    # Can be overridden by setting DATABASE_URL in .env (e.g. for PostgreSQL or MySQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(basedir, 'database', 'smart_study_planner.db')}"
    )
    # Disable event system modification overhead
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Live AI keys (from .env). Gemini is used when its key is set, otherwise OpenAI.
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
