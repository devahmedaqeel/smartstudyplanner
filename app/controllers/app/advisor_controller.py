"""
AppAdvisorController
--------------------
Handles the AI Academic Advisor Copilot ("StudyBuddy AI").
Provides conversational study strategy guidance, conceptual explanations,
and exam triage using the Dual-Engine AIService (OpenAI when key present,
deterministic offline knowledge base when unconfigured or offline).
"""

from flask import render_template, request, redirect, url_for, session, jsonify, g
from core import query
from app.models.exam import Exam
from app.models.risk_assessment import RiskAssessment
from app.models.subject import Subject
from app.services.common.ai_service import AIService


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

        # Retrieve chat history from session or initialize
        chat_history = session.get("advisor_chat_history", [])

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
            session["advisor_chat_history"] = chat_history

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

        chat_history = session.get("advisor_chat_history", [])

        # Append student message
        chat_history.append({"role": "user", "content": user_message})

        # Generate response via AIService
        ai_response = AIService.chat_with_advisor(
            user_message=user_message,
            chat_history=chat_history,
            student_context=context_summary
        )

        # Append assistant message
        chat_history.append({
            "role": "assistant",
            "content": ai_response.get("reply", "I am here to help you study."),
            "source": ai_response.get("source", "StudyBuddy"),
            "badge": ai_response.get("badge", "bg-primary-subtle text-primary border border-primary-subtle")
        })

        # Keep history manageable (last 16 messages)
        if len(chat_history) > 16:
            chat_history = chat_history[-16:]

        session["advisor_chat_history"] = chat_history
        session.modified = True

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
        session.pop("advisor_chat_history", None)
        return redirect(url_for("app.advisor_index"))

