"""
AppFlashcardController
----------------------
Handles the Active Recall Flashcards & Spaced Repetition Module.
Coordinates flashcard drills, 3D card review, self-grading,
and auto-generation from syllabus topics.
"""

from flask import render_template, request, redirect, url_for, flash, jsonify, g
from app.models.flashcard import Flashcard
from app.models.subject import Subject
from app.models.task import Task


class AppFlashcardController:
    """Controller for Active Recall Flashcards."""

    @staticmethod
    def index():
        """Render the Flashcards Drill & Deck view."""
        student_id = g.current_student["id"]

        subject_id = request.args.get("subject_id", type=int)
        mastery_filter = request.args.get("mastery", "ALL")

        cards = Flashcard.get_by_user(student_id, subject_id=subject_id, mastery_level=mastery_filter)
        summary = Flashcard.get_summary_stats(student_id)
        subjects = Subject.get_by_user(student_id, status=1)

        # Available tasks that can be linked to flashcards
        tasks = Task.get_by_user(student_id, status=1)

        return render_template(
            "app/flashcards/index.html",
            cards=cards,
            summary=summary,
            subjects=subjects,
            tasks=tasks,
            current_subject=subject_id,
            current_mastery=mastery_filter,
            mastery_levels=Flashcard.MASTERY_LEVELS
        )

    @staticmethod
    def create():
        """Create a new manual flashcard."""
        student_id = g.current_student["id"]

        subject_id = request.form.get("subject_id", type=int)
        task_id = request.form.get("task_id", type=int)
        question = request.form.get("question", "").strip()
        answer = request.form.get("answer", "").strip()

        if not subject_id or not question or not answer:
            flash("Subject, Question, and Answer are required fields.", "danger")
            return redirect(url_for("app.flashcards_index"))

        Flashcard.create(student_id, subject_id, question, answer, task_id=task_id)
        flash("Flashcard created successfully!", "success")
        return redirect(url_for("app.flashcards_index"))

    @staticmethod
    def review(card_id):
        """Record recall rating ('EASY', 'MEDIUM', 'HARD') and recalibrate topic confidence."""
        student_id = g.current_student["id"]
        rating = request.form.get("rating", "MEDIUM").upper()

        if rating not in ["EASY", "MEDIUM", "HARD"]:
            rating = "MEDIUM"

        new_mastery = Flashcard.record_review(card_id, student_id, rating)
        if new_mastery:
            flash(f"Active Recall logged! Card updated to '{new_mastery}'. Topic confidence recalibrated.", "success")
        else:
            flash("Flashcard not found.", "danger")

        return redirect(url_for("app.flashcards_index"))

    @staticmethod
    def generate_from_topics():
        """1-Click generation of flashcards from all active syllabus topics."""
        student_id = g.current_student["id"]
        subject_id = request.form.get("subject_id", type=int)

        count = Flashcard.generate_from_topics(student_id, subject_id)
        if count > 0:
            flash(f"Generated {count} new active recall flashcards from your course syllabus!", "success")
        else:
            flash("All current topics already have active flashcards in your deck.", "info")

        return redirect(url_for("app.flashcards_index"))

    @staticmethod
    def delete(card_id):
        """Delete a flashcard."""
        student_id = g.current_student["id"]
        Flashcard.delete(card_id, student_id)
        flash("Flashcard deleted.", "info")
        return redirect(url_for("app.flashcards_index"))

