"""
AIService
---------
Live AI integration service (Google Gemini / OpenAI) with an offline fallback.
Provides live study recommendations, personalized recovery plans and the
StudyBuddy advisor chat.

How the live AI is reached:
  1. GEMINI (or OpenAI) key in the local .env file -> live AI.
     Primary model first; if Google is busy it retries, then uses backup models.
  2. OFFLINE: no key, no internet, or every model failed ->
     the methods return None and the caller uses the deterministic heuristic engine.

The app never breaks because of the AI: every failure simply returns None.
"""

import os
import json
import time
from collections import deque

from app.services.common.llm_client import (
    ChatCompletionClient, GEMINI_ENDPOINT, OPENAI_ENDPOINT, NETWORK_ERROR, INVALID_KEY,
)

try:
    from flask import current_app
except ImportError:
    current_app = None


class AIService:
    """Service for live AI chat completions with offline fallback."""

    # Default Gemini model chain, verified with real API calls
    # (Dec 2026): primary first, then backups used when the primary is busy/retired.
    DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
    DEFAULT_GEMINI_BACKUP_MODELS = "gemini-3.5-flash-lite,gemini-flash-lite-latest"

    # When there is no internet or the key is invalid, skip live AI for this many
    # seconds so pages do not keep waiting (they use the offline engine instead).
    # A busy/slow Gemini does NOT trigger this: the next request simply tries again.
    FAILURE_COOLDOWN_SECONDS = 30

    # Dashboard advice is cached for this many seconds (see generate_dashboard_recommendation)
    RECOMMENDATION_CACHE_SECONDS = 30 * 60

    # Simple rate limit: at most this many live AI requests per minute (protects the
    # API quota from accidental floods, e.g. many quick clicks). Extra requests use offline mode.
    MAX_LIVE_REQUESTS_PER_MINUTE = 20
    _recent_request_times = deque()

    # Remembered between calls (simple class variables)
    last_model_used = None
    last_failure_time = 0.0
    _recommendation_cache = {}   # {prompt text: (time saved, advice text)}

    # ------------------------------------------------------------------ #
    # Configuration helpers
    # ------------------------------------------------------------------ #
    @classmethod
    def _setting(cls, name, default=""):
        """Read a setting from environment variables first, then Flask config."""
        value = os.environ.get(name, "").strip()
        if not value and current_app:
            try:
                value = str(current_app.config.get(name) or "").strip()
            except Exception:
                value = ""
        return value or default

    @classmethod
    def get_gemini_key(cls):
        """Gemini key from the local .env (empty if not set)."""
        return cls._setting("GEMINI_API_KEY")

    @classmethod
    def using_gemini(cls):
        """True when a developer Gemini key is set (Gemini takes priority over OpenAI)."""
        return bool(cls.get_gemini_key())

    @classmethod
    def get_openai_key(cls):
        """OpenAI key from the local .env (empty if not set)."""
        return cls._setting("OPENAI_API_KEY")

    @classmethod
    def get_api_key(cls):
        """Active key: Gemini first, then OpenAI. Never sent to the browser."""
        if cls.using_gemini():
            return cls.get_gemini_key()
        return cls.get_openai_key()

    @classmethod
    def get_model(cls):
        """Primary model name."""
        if cls.using_gemini():
            return cls._setting("GEMINI_MODEL", cls.DEFAULT_GEMINI_MODEL)
        return cls._setting("OPENAI_MODEL", "gpt-4o-mini")

    @classmethod
    def get_model_chain(cls):
        """Primary model followed by backup models."""
        if cls.using_gemini():
            backups = cls._setting("GEMINI_BACKUP_MODELS", cls.DEFAULT_GEMINI_BACKUP_MODELS)
            return [cls.get_model()] + [m.strip() for m in backups.split(",")]
        return [cls.get_model()]

    @classmethod
    def get_mode(cls):
        """Which way live AI is reached: 'gemini', 'openai' or 'offline'."""
        key = cls.get_api_key()
        if key and len(key) >= 15 and not key.startswith("your_"):
            return "gemini" if cls.using_gemini() else "openai"
        return "offline"

    @classmethod
    def get_mode_label(cls):
        """Human friendly description of the AI mode (shown in Admin -> Settings)."""
        labels = {
            "gemini": "Live AI via Gemini key (.env)",
            "openai": "Live AI via OpenAI key (.env)",
            "offline": "Offline heuristic mode",
        }
        return labels[cls.get_mode()]

    @classmethod
    def get_source_label(cls):
        """Friendly name of the AI that produced the last answer (shown on AI badges)."""
        model = cls.last_model_used or cls.get_model()
        if cls.get_mode() == "openai":
            return f"OpenAI ({model})"
        return f"Google Gemini ({model})"

    @classmethod
    def is_available(cls):
        """True when a live AI key is configured."""
        return cls.get_mode() != "offline"

    # ------------------------------------------------------------------ #
    # Sending a chat request
    # ------------------------------------------------------------------ #
    @classmethod
    def call_chat_completion(cls, messages, temperature=0.7, max_tokens=1200, json_mode=False, timeout=30):
        """
        Ask the live AI and return the answer text, or None on any failure.
        timeout = the maximum total seconds to wait (including retries and backup models).
        """
        mode = cls.get_mode()
        if mode == "offline":
            return None

        # A live call failed a few seconds ago: use offline mode right away
        if time.time() - cls.last_failure_time < cls.FAILURE_COOLDOWN_SECONDS:
            print("[AIService] Live AI failed recently, using offline fallback for now.")
            return None

        # Rate limit: forget requests older than 60 seconds, then check the count
        now = time.time()
        while cls._recent_request_times and cls._recent_request_times[0] < now - 60:
            cls._recent_request_times.popleft()
        if len(cls._recent_request_times) >= cls.MAX_LIVE_REQUESTS_PER_MINUTE:
            print("[AIService] Rate limit reached (too many AI requests this minute), using offline fallback.")
            return None
        cls._recent_request_times.append(now)

        return cls._call_direct(messages, temperature, max_tokens, json_mode, timeout)

    @classmethod
    def _call_direct(cls, messages, temperature, max_tokens, json_mode, timeout):
        """Call Gemini/OpenAI with the key from the local .env (retries + backup models)."""
        is_gemini = cls.using_gemini()
        client = ChatCompletionClient(
            api_key=cls.get_api_key(),
            models=cls.get_model_chain(),
            endpoint=GEMINI_ENDPOINT if is_gemini else OPENAI_ENDPOINT,
            is_gemini=is_gemini,
            log_prefix="[AIService]",
        )
        result = client.chat(messages, temperature=temperature, max_tokens=max_tokens,
                             json_mode=json_mode, time_budget=timeout)
        if result.ok:
            cls.last_model_used = result.model
            return result.text
        print(f"[AIService] Live AI unavailable ({result.error}), using offline fallback.")
        if result.error in (NETWORK_ERROR, INVALID_KEY):
            cls.last_failure_time = time.time()
        return None

    @classmethod
    def generate_recovery_plan(cls, exam_data, pending_topics, assessment_data, user_profile):
        """
        Prompt OpenAI to synthesize a personalized, structured recovery plan in JSON format.
        Returns parsed dict with 'strategy_summary', 'daily_extra_hours_needed', and 'recovery_actions'.
        """
        if not cls.is_available():
            return None

        # Build topic summary for prompt
        topic_summaries = []
        for t in (pending_topics or [])[:8]:
            topic_summaries.append(
                f"- [ID:{t.get('id')}] {t.get('title')} (Difficulty: {t.get('difficulty')}, "
                f"Confidence: {t.get('confidence_rating', 0)}/5, Est: {t.get('estimated_duration_minutes', 60)}m)"
            )
        topics_str = "\n".join(topic_summaries) if topic_summaries else "All syllabus topics covered."

        # Extract risk factors
        risk_factors_list = assessment_data.get("risk_factors", [])
        risk_factors_text = ""
        if isinstance(risk_factors_list, list):
            for rf in risk_factors_list:
                if isinstance(rf, dict):
                    risk_factors_text += f"- {rf.get('title')}: {rf.get('message')}\n"
                elif isinstance(rf, str):
                    risk_factors_text += f"- {rf}\n"

        system_prompt = (
            "You are an empathetic, highly effective academic study advisor and cognitive performance coach "
            "for undergraduate university students. Your goal is to construct an actionable, high-yield study "
            "recovery plan for a student who is preparing for an upcoming exam.\n"
            "You must return ONLY a valid JSON object matching the requested schema without any markdown formatting or commentary."
        )

        user_prompt = f"""
Student Profile:
- Name: {user_profile.get('full_name', 'Student')}
- Daily Target Capacity: {user_profile.get('preferred_daily_hours', 3.0)} hours/day
- Max Daily Limit (Burnout Ceiling): {user_profile.get('max_daily_capacity_hours', 6.0)} hours/day

Exam Details:
- Title: {exam_data.get('title')} ({exam_data.get('subject_code', '')} — {exam_data.get('subject_name', '')})
- Days Remaining: {exam_data.get('days_remaining', 3)} days
- Readiness Score: {assessment_data.get('readiness_score', 40.0)}%
- Risk Level: {assessment_data.get('risk_level', 'HIGH')}
- Velocity Deficit: {assessment_data.get('velocity_deficit_hours', 0.0)} hours backlog

Detected Risk Factors:
{risk_factors_text or 'Approaching exam with pending syllabus material.'}

Incomplete Topics to Triage:
{topics_str}

Return a JSON object with EXACTLY this structure:
{{
  "strategy_summary": "2-3 sentences of clear, motivating, tactical study advice addressing the root causes and prioritization.",
  "daily_extra_hours_needed": 1.5,
  "recovery_actions": [
    {{
      "step": 1,
      "title": "Clear action title (e.g. Priority Triage: [Topic Name])",
      "detail": "Actionable instructions (e.g. 60m focus block on definitions and edge cases before attempting problems).",
      "task_id": 12,
      "duration_minutes": 60,
      "priority": "HIGH",
      "badge": "bg-danger text-white",
      "icon": "bi-exclamation-octagon"
    }},
    {{
      "step": 2,
      "title": "Practice & Reinforcement: [Topic Name]",
      "detail": "Actionable instructions for core application and problem-solving.",
      "task_id": 14,
      "duration_minutes": 45,
      "priority": "MEDIUM",
      "badge": "bg-warning text-dark",
      "icon": "bi-lightning-charge"
    }},
    {{
      "step": 3,
      "title": "Weekend Intensive Deficit Buffer",
      "detail": "Concrete catch-up block to eliminate backlog.",
      "task_id": null,
      "duration_minutes": 90,
      "priority": "HIGH",
      "badge": "bg-primary text-white",
      "icon": "bi-calendar-plus"
    }},
    {{
      "step": 4,
      "title": "Active Recall & Formula Verification Sprint",
      "detail": "Closed-book self-testing block.",
      "task_id": null,
      "duration_minutes": 30,
      "priority": "LOW",
      "badge": "bg-info text-dark",
      "icon": "bi-patch-check"
    }}
  ]
}}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        raw_response = cls.call_chat_completion(messages, temperature=0.6, json_mode=True, timeout=40)
        if not raw_response:
            return None

        try:
            # Some models wrap JSON in ```json ... ``` fences: remove them first
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.strip("`")
                if cleaned.lower().startswith("json"):
                    cleaned = cleaned[4:]
            parsed = json.loads(cleaned.strip())
            if "strategy_summary" in parsed and "recovery_actions" in parsed and isinstance(parsed["recovery_actions"], list):
                # Ensure daily_extra_hours_needed is a valid float
                parsed["daily_extra_hours_needed"] = round(float(parsed.get("daily_extra_hours_needed", 1.0)), 1)
                return parsed
        except Exception as e:
            print(f"[AIService] Failed to parse OpenAI recovery plan response: {e}")

        return None

    @classmethod
    def generate_dashboard_recommendation(cls, student_profile, high_risk_exam=None, today_sessions=None, pending_tasks=None):
        """
        Generate a dynamic, high-impact daily study recommendation for the student dashboard.
        Returns a string advice text, or None if OpenAI is unavailable.
        """
        if not cls.is_available():
            return None

        name = student_profile.get("full_name", "Student") if student_profile else "Student"
        exam_info = "No urgent exams in next 3 days."
        if high_risk_exam:
            exam_info = (
                f"{high_risk_exam.get('title')} ({high_risk_exam.get('subject_code')}) is at {high_risk_exam.get('assessment', {}).get('risk_level', 'HIGH')} RISK "
                f"({high_risk_exam.get('assessment', {}).get('readiness_score')}% readiness) in {high_risk_exam.get('days_remaining')} days."
            )

        task_titles = [t.get("title") for t in (pending_tasks or [])[:3]]
        tasks_info = ", ".join(task_titles) if task_titles else "No immediate pending tasks."

        messages = [
            {
                "role": "system",
                "content": "You are a concise, motivating academic coach. Give a 1-2 sentence high-impact study recommendation for today. Return plain text only."
            },
            {
                "role": "user",
                "content": f"Student: {name}. Urgent Exam: {exam_info}. Top Priority Topics: {tasks_info}. Give actionable guidance for today."
            }
        ]

        # Reuse the same advice for 30 minutes while the student's situation is unchanged.
        # This keeps the dashboard fast and saves API quota (it loads very often).
        cache_key = messages[1]["content"]
        cached = cls._recommendation_cache.get(cache_key)
        if cached and time.time() - cached[0] < cls.RECOMMENDATION_CACHE_SECONDS:
            return cached[1]

        raw = cls.call_chat_completion(messages, temperature=0.7, max_tokens=150, timeout=12)
        if raw:
            advice = raw.strip().replace('"', '')
            cls._recommendation_cache[cache_key] = (time.time(), advice)
            return advice
        return None

    @classmethod
    def chat_with_advisor(cls, user_message, chat_history=None, student_context=None):
        """
        Conversational assistant method for StudyBuddy AI.
        If OpenAI is available, prompts LLM with student context + history.
        If unconfigured or offline, uses the built-in deterministic academic knowledge base.
        """
        if cls.is_available():
            try:
                system_prompt = (
                    "You are 'StudyBuddy AI', an encouraging, world-class academic study coach, tutor, and mentor "
                    "for undergraduate university students. You help students plan their study sprints, explain complex CS/SE topics "
                    "simply, overcome exam anxiety, and give prioritized, actionable revision strategies.\n"
                    f"Student Context:\n{student_context or 'Undergraduate Software Engineering Student'}\n"
                    "Keep your answers friendly, formatted with markdown (bullet points, bold text), concise (2-3 paragraphs max), and actionable."
                )
                messages = [{"role": "system", "content": system_prompt}]
                for msg in (chat_history or [])[-6:]:
                    messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
                messages.append({"role": "user", "content": user_message})

                response = cls.call_chat_completion(messages, temperature=0.7, max_tokens=600, timeout=30)
                if response:
                    return {
                        "reply": response.strip(),
                        "source": cls.get_source_label(),
                        "is_ai": True,
                        "badge": "bg-success-subtle text-success border border-success-subtle"
                    }
            except Exception as e:
                print(f"[AIService] Chat completion error: {e}")

        # Deterministic Offline Knowledge Base Fallback
        return {
            "reply": cls._offline_advisor_fallback(user_message, student_context),
            "source": "Offline Academic Knowledge Base",
            "is_ai": False,
            "badge": "bg-secondary-subtle text-secondary border border-secondary-subtle"
        }

    @classmethod
    def _offline_advisor_fallback(cls, message, context=None):
        """Rule-based, high-yield academic advice engine for offline defense execution."""
        msg = (message or "").lower()

        if any(w in msg for w in ["procrastinat", "lazy", "motivation", "tired", "distract", "can't study"]):
            return (
                "### 🎯 Overcoming Study Resistance & Procrastination\n\n"
                "When a study task feels overwhelming, our brain creates resistance. Here is the **5-Minute Activation Technique**:\n\n"
                "1. **Commit to Only 5 Minutes:** Tell yourself you will work on your hardest topic for just 5 minutes using the **Pomodoro Focus Timer** (available in the top navbar).\n"
                "2. **Lower the Barrier:** Open your lecture notes to the exact page. Do not worry about mastering the whole chapter right now; just read the first two subheadings.\n"
                "3. **Eliminate Friction:** Put your phone in another room or turn off Wi-Fi. Action produces motivation, not the other way around!"
            )

        if any(w in msg for w in ["cs301", "data structure", "tree", "graph", "algorithm", "dijkstra", "hard"]):
            return (
                "### 🌳 Data Structures & Algorithms Revision Strategy\n\n"
                "For high-cognitive load topics like **Trees, Graphs, and Dynamic Programming**:\n\n"
                "- **Phase 1 (Concepts - 45 mins):** Draw the data structure on paper. Trace Binary Search Tree insertion and deletion step-by-step with pen and paper.\n"
                "- **Phase 2 (Complexity Verification):** Memorize the Time & Space complexities ($O(\\log n)$ average vs $O(n)$ worst case for unbalanced trees).\n"
                "- **Phase 3 (Active Recall):** Close the textbook and explain the algorithm aloud. If you have an active recovery plan on your dashboard, follow the prioritized triage blocks!"
            )

        if any(w in msg for w in ["cs304", "database", "sql", "normalization", "query", "rdbms"]):
            return (
                "### 🗄️ Database Systems High-Yield Checklist\n\n"
                "Ensure mastery of these high-frequency assessment areas:\n\n"
                "1. **Normalization Rules:** Practice decomposing tables from 1NF $\\to$ 2NF $\\to$ 3NF / BCNF. Look out for transitive dependencies ($A \\to B, B \\to C$).\n"
                "2. **SQL Query Drills:** Write raw SQL queries using `GROUP BY`, `HAVING`, and `LEFT JOIN` on sample employee/department schemas.\n"
                "3. **ACID Properties:** Be ready to define and give real-world banking examples for Atomicity, Consistency, Isolation, and Durability."
            )

        if any(w in msg for w in ["radar", "risk", "readiness", "score", "percentage", "deficit"]):
            return (
                "### 🛡️ How Your AI Risk Radar Works\n\n"
                "Your **Readiness Score (0–100%)** is calculated deterministically from four core pillars:\n\n"
                "- **Topic Syllabus Coverage (50%):** Percentage of required syllabus topics marked as completed.\n"
                "- **Session Adherence (25%):** Penalizes missed or postponed study blocks in the last 7 days.\n"
                "- **Confidence Rating (15%):** Your 1–5 self-assessed mastery across individual chapters.\n"
                "- **Velocity Deficit Ratio (10%):** Compares estimated hours required against your remaining calendar lead time.\n\n"
                "To rapidly improve your score: complete high-difficulty pending topics and adopt your **1-Click Recovery Plan**!"
            )

        if any(w in msg for w in ["exam", "prepare", "revision", "time", "plan", "urgent"]):
            return (
                "### ⚡ Strategic 72-Hour Exam Sprint\n\n"
                "With exams approaching rapidly, switch from passive reading to **High-Yield Triage**:\n\n"
                "1. **Triage the Material:** Focus 70% of remaining time on topics marked `HARD` and `HIGH` priority on your task list.\n"
                "2. **Active Recall over Highlighting:** Self-test with past midterm questions rather than passively re-reading slides.\n"
                "3. **Protect Sleep:** Cramming through the night reduces cognitive retrieval by up to 40%. Keep your daily study under your 6-hour ceiling and rest properly."
            )

        # Default friendly academic guidance
        return (
            "### 👋 Hello! I am StudyBuddy AI, your academic companion.\n\n"
            "I analyze your curriculum, upcoming exam milestones, and study velocity to help you succeed. Here are some things you can ask me:\n\n"
            "- *'How should I prioritize my upcoming exams?'*\n"
            "- *'Give me a 3-step revision guide for Data Structures.'*\n"
            "- *'How can I recover from 2 missed study blocks?'*\n"
            "- *'Explain my AI Risk Radar score and velocity deficit.'*\n\n"
            "Feel free to ask any question or click one of the quick prompts above!"
        )

