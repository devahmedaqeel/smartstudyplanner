"""
AdvisorHistoryService
---------------------
Stores each student's StudyBuddy AI chat history in a small JSON file on the
server: instance/advisor_chats/student_<id>.json

WHY NOT THE SESSION COOKIE?
    Browsers reject cookies larger than about 4 KB. Live AI answers are long, so
    after 2-3 questions the cookie became too big, the browser silently dropped
    it, and new answers disappeared from the chat. A file has no such limit.
"""

import os
import json
from config import basedir

# Folder for chat files (inside instance/, which is never committed or shipped)
CHAT_FOLDER = os.path.join(basedir, "instance", "advisor_chats")

# Keep only the most recent messages
MAX_MESSAGES = 30


class AdvisorHistoryService:
    """Load, save and clear a student's advisor chat history."""

    @staticmethod
    def _file_path(student_id):
        # int() guarantees the file name is just a number (no path tricks possible)
        return os.path.join(CHAT_FOLDER, f"student_{int(student_id)}.json")

    @staticmethod
    def load(student_id):
        """Return the list of chat messages (empty list if none or unreadable)."""
        path = AdvisorHistoryService._file_path(student_id)
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8") as f:
                history = json.load(f)
            return history if isinstance(history, list) else []
        except (OSError, ValueError):
            return []

    @staticmethod
    def save(student_id, history):
        """Save the chat messages (keeps only the latest MAX_MESSAGES)."""
        os.makedirs(CHAT_FOLDER, exist_ok=True)
        with open(AdvisorHistoryService._file_path(student_id), "w", encoding="utf-8") as f:
            json.dump(history[-MAX_MESSAGES:], f, ensure_ascii=False)

    @staticmethod
    def clear(student_id):
        """Delete the student's chat history."""
        path = AdvisorHistoryService._file_path(student_id)
        if os.path.exists(path):
            os.remove(path)
