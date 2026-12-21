"""
AppAdvisorController
--------------------
Handles the AI Academic Advisor Copilot ("StudyBuddy AI").
Provides conversational study strategy guidance, conceptual explanations,
and exam triage using AIService (live Gemini AI through the secure backend, or the
deterministic offline knowledge base when live AI is unavailable).
"""

from flask import render_template, request, redirect, url_for, session, jsonify, g, flash
from core import query
from app.models.exam import Exam
from app.models.risk_assessment import RiskAssessment
from app.models.subject import Subject
from app.services.common.ai_service import AIService
from app.services.app.advisor_history_service import AdvisorHistoryService

# Longest question a student may send (keeps AI requests small and safe)
MAX_MESSAGE_LENGTH = 2000


class AppAdvisorController:
    """Controller for StudyBuddy AI Academic Advisor."""

    @staticmethod
    def index():
        """Render the advisor chat interface."""
        student_id = g.current_student["id"]
        student = g.current_student

        # Fetch academic context for smart prompts
        exams = Exam.get_by_user(student_id, status=1)
        subjects = Subject.get_by_user(student_id, status=1)

        # Retrieve chat history from the student's history file
        chat_history = AdvisorHistoryService.load(student_id)

        # Default greeting if empty
        if not chat_history:
            chat_history = [
                {
                    "role": "assistant",
                    "content": (
                        f"Hello **{student.get('full_name', 'Student')}**! 👋 I am **StudyBuddy AI**, your academic copilot.\n\n"
                        "I have analyzed your curriculum and upcoming exam milestones. Ask me anything about exam strategies, "
                        "topic explanations, or how to tackle your high-risk courses."
                    ),
                    "source": "System Welcome",
                    "badge": "bg-primary-subtle text-primary border border-primary-subtle"
                }
            ]
            AdvisorHistoryService.save(student_id, chat_history)

        # Recommended quick prompt questions
        quick_prompts = [
            {"label": "🎯 72-Hour Exam Sprint", "prompt": "Give me a high-yield 72-hour revision sprint strategy for my upcoming exams."},
            {"label": "🌳 Data Structures Guide", "prompt": "How should I revise Binary Search Trees and Graph algorithms effectively?"},
            {"label": "⚡ Overcome Procrastination", "prompt": "I feel study resistance and procrastination today. How can I get started?"},
            {"label": "🛡️ Explain My Radar Score", "prompt": "Explain how my AI Risk Radar score and velocity deficit are calculated."},
            {"label": "🗄️ Database Normalization Drills", "prompt": "Give me high-yield revision tips for Database Systems (CS304) and Normalization."}
        ]

        return render_template(
            "app/advisor/index.html",
            chat_history=chat_history,
            quick_prompts=quick_prompts,
            exams=exams,
            subjects=subjects,
            ai_available=AIService.is_available()
        )

    @staticmethod
    def chat():
        """Process a chat message from the student."""
        student_id = g.current_student["id"]
        student = g.current_student

        # Support both form submission and JSON AJAX
        if request.is_json:
            data = request.get_json() or {}
            user_message = data.get("message", "").strip()
        else:
            user_message = request.form.get("message", "").strip()

        if not user_message:
            if request.is_json:
                return jsonify({"error": "Message is required"}), 400
            return redirect(url_for("app.advisor_index"))

        if len(user_message) > MAX_MESSAGE_LENGTH:
            if request.is_json:
                return jsonify({"error": f"Message is too long (max {MAX_MESSAGE_LENGTH} characters)"}), 400
            flash(f"Your message is too long. Please keep it under {MAX_MESSAGE_LENGTH} characters.", "warning")
            return redirect(url_for("app.advisor_index"))

        # Build real-time student context for the AI
        exams = Exam.get_by_user(student_id, status=1)
        high_risk_exams = []
        for ex in exams:
            ass = RiskAssessment.get_by_exam(ex["id"], student_id)
            if ass and ass.get("risk_level") == "HIGH":
                high_risk_exams.append(f"{ex['title']} in {ex.get('days_remaining')} days ({ass.get('readiness_score')}% readiness)")

        context_summary = (
            f"Student: {student.get('full_name')} (@{student.get('username')})\n"
            f"Target Capacity: {student.get('preferred_daily_hours', 3.0)} hrs/day\n"
            f"Active Urgent Exams: {', '.join(high_risk_exams) if high_risk_exams else 'No acute high-risk exams'}"
        )

        chat_history = AdvisorHistoryService.load(student_id)

        # Generate response via AIService. The earlier messages are passed as
        # history; the new question is passed separately (so it is not sent twice).
        ai_response = AIService.chat_with_advisor(
            user_message=user_message,
            chat_history=[m for m in chat_history if m.get("role") in ("user", "assistant")],
            student_context=context_summary
        )

        # Append student message
        chat_history.append({"role": "user", "content": user_message})

        # Append assistant message
        chat_history.append({
            "role": "assistant",
            "content": ai_response.get("reply", "I am here to help you study."),
            "source": ai_response.get("source", "StudyBuddy"),
            "badge": ai_response.get("badge", "bg-primary-subtle text-primary border border-primary-subtle")
        })

        # Save (the service keeps only the most recent messages)
        AdvisorHistoryService.save(student_id, chat_history)

        if request.is_json:
            return jsonify({
                "reply": ai_response.get("reply"),
                "source": ai_response.get("source"),
                "badge": ai_response.get("badge")
            })

        return redirect(url_for("app.advisor_index"))

    @staticmethod
    def clear():
        """Clear conversation history."""
        AdvisorHistoryService.clear(g.current_student["id"])
        session.pop("advisor_chat_history", None)  # remove old cookie-based history too
        return redirect(url_for("app.advisor_index"))

