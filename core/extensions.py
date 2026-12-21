"""
Core Database & Raw SQL Helpers
-------------------------------
Initializes the SQLAlchemy engine and provides simple, student-friendly
raw SQL helper functions for executing queries without complex ORM overhead.
"""

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text, event
from sqlalchemy.engine import Engine

# Central database instance
db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Enables foreign key constraint enforcement in SQLite."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def query(sql, params=None):
    """
    Executes a raw SQL SELECT query.
    Returns a list of dicts (e.g. [{'id': 1, 'name': 'Data Structures'}, ...]).
    """
    params = params or {}
    result = db.session.execute(text(sql), params)
    return [dict(row._mapping) for row in result]


def query_one(sql, params=None):
    """
    Executes a raw SQL SELECT query and returns the first row as a dict, or None.
    """
    rows = query(sql, params)
    return rows[0] if rows else None


def execute(sql, params=None):
    """
    Executes a raw SQL INSERT, UPDATE, or DELETE query and commits changes.
    Returns the cursor result (e.g. lastrowid or rowcount).
    """
    params = params or {}
    result = db.session.execute(text(sql), params)
    db.session.commit()
    return result.lastrowid
