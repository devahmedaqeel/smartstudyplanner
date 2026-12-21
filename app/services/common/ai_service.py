"""
AIService
---------
Dual-Engine OpenAI LLM Integration Service.
Provides live, dynamic AI study recommendations, personalized recovery plans,
and causal explainability insights when an OPENAI_API_KEY is configured.

Features 100% graceful degradation: if the API key is missing, invalid, rate-limited,
or the system is offline, it safely returns None so the caller smoothly falls back
to the deterministic heuristic engine without breaking the application.
"""

import os
import json
import time
import urllib.request
import urllib.error
try:
    from flask import current_app
except ImportError:
    current_app = None


class AIService:
    """Service for OpenAI Chat Completion integration with offline fallback."""

    OPENAI_ENDPOINT = "https://api.openai.com/v1/chat/completions"
    # Google Gemini offers an OpenAI-compatible endpoint, so the same request
    # format works for both providers. Only the URL, key and model change.
    GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"

    @classmethod
    def get_gemini_key(cls):
        """Retrieve Google Gemini API key from environment (empty if not set)."""
        return os.environ.get("GEMINI_API_KEY", "").strip()

    @classmethod
    def using_gemini(cls):
        """True when a Gemini key is configured (Gemini takes priority over OpenAI)."""
        return bool(cls.get_gemini_key())

    @classmethod
    def get_endpoint(cls):
        """Return the chat completion URL of the active AI provider."""
        if cls.using_gemini():
            return cls.GEMINI_ENDPOINT
        return cls.OPENAI_ENDPOINT

    @classmethod
    def get_source_label(cls):
        """Friendly name of the active AI provider, shown on AI badges."""
        if cls.using_gemini():
            return f"Google Gemini ({cls.get_model()})"
        return f"OpenAI ({cls.get_model()})"

    @classmethod
    def get_api_key(cls):
        """Retrieve the active API key: Gemini first, then OpenAI."""
        if cls.using_gemini():
            return cls.get_gemini_key()
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key and current_app:
            try:
                key = (current_app.config.get("OPENAI_API_KEY") or "").strip()
            except Exception:
                pass
        return key

    @classmethod
    def get_model(cls):
        """Retrieve the model name for the active AI provider."""
        if cls.using_gemini():
            return os.environ.get("GEMINI_MODEL", "").strip() or "gemini-2.5-flash"
        model = os.environ.get("OPENAI_MODEL", "").strip()
        if not model and current_app:
            try:
                model = (current_app.config.get("OPENAI_MODEL") or "").strip()
            except Exception:
                pass
        return model or "gpt-4o-mini"

    @classmethod
    def is_available(cls):
        """
        Check if OpenAI API is configured.
        Returns True if a valid-looking API key is provided, False otherwise.
        """
        key = cls.get_api_key()
        return bool(key and len(key) >= 15 and not key.startswith("your_"))

    # Backup Gemini model, tried when the main model is busy (HTTP 503/429)
    # or has been retired by Google (HTTP 404). It is fast and lightweight.
    GEMINI_BACKUP_MODEL = "gemini-3.5-flash-lite"

    # HTTP status codes that mean "the server is busy, try again".
    RETRYABLE_STATUS_CODES = (429, 500, 503, 504)

    @classmethod
    def call_chat_completion(cls, messages, temperature=0.7, max_tokens=1200, json_mode=False, timeout=12):
        """
        Send a chat request to the AI provider (Gemini or OpenAI).
        Returns the text response string, or None on failure.

        Reliability steps (so the demo keeps working when Google is busy):
          1. Try the main model.
          2. If the server is busy, wait 1 second and try the main model again.
          3. If it still fails (Gemini only), try the backup model once.
          4. If everything fails, return None so the caller uses the offline heuristic.
        """
        if not cls.get_api_key():
            return None

        main_model = cls.get_model()

        # Steps 1 and 2: main model, with one retry when the server is busy
        for attempt in range(2):
            text, status = cls._send_request(main_model, messages, temperature, max_tokens, json_mode, timeout)
            if text:
                return text
            if status not in cls.RETRYABLE_STATUS_CODES and status != "timeout":
                break  # Not a "busy" error (e.g. wrong key), so retrying will not help
            time.sleep(1)

        # Step 3: Gemini backup model
        if cls.using_gemini() and main_model != cls.GEMINI_BACKUP_MODEL:
            print(f"[AIService] Main model '{main_model}' failed, trying backup '{cls.GEMINI_BACKUP_MODEL}'")
            text, status = cls._send_request(cls.GEMINI_BACKUP_MODEL, messages, temperature, max_tokens, json_mode, timeout)
            if text:
                return text

        # Step 4: give up and let the caller use the deterministic fallback
        return None

    @classmethod
    def _send_request(cls, model, messages, temperature, max_tokens, json_mode, timeout):
        """
        Make ONE HTTP POST to the provider using the standard library (urllib).
        Returns a pair: (response_text or None, status).
        status is 200 on success, the HTTP error code, "timeout", or "error".
        """
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        # Gemini 2.5 Flash / Flash-Lite can spend output tokens on hidden thinking,
        # which may leave the visible answer empty. Turn thinking off for them.
        if cls.using_gemini() and ("2.5-flash" in model or "flash-lite" in model):
            payload["reasoning_effort"] = "none"

        data_bytes = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cls.get_api_key()}",
            "User-Agent": "SmartStudyPlanner-FYP/2026"
        }

        req = urllib.request.Request(cls.get_endpoint(), data=data_bytes, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                parsed = json.loads(response.read().decode("utf-8"))
                choices = parsed.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "")
                    return content, 200
                return None, "error"
        except urllib.error.HTTPError as he:
            try:
                err_body = he.read().decode("utf-8")
                print(f"[AIService] HTTPError {he.code} ({model}): {err_body[:300]}")
            except Exception:
                print(f"[AIService] HTTPError {he.code} ({model})")
            # 404 = model retired; treat it like "busy" so the backup model is tried
            if he.code == 404:
                return None, 503
            return None, he.code
        except (TimeoutError, OSError) as te:
            if isinstance(te, urllib.error.URLError) and not isinstance(getattr(te, "reason", None), TimeoutError):
                print(f"[AIService] Network error (no internet?): {te.reason}")
                return None, "error"
            print(f"[AIService] Request timed out ({model})")
            return None, "timeout"
        except Exception as ex:
            print(f"[AIService] Unexpected error in _send_request: {ex}")
            return None, "error"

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

        raw_response = cls.call_chat_completion(messages, temperature=0.6, json_mode=True, timeout=15)
        if not raw_response:
            return None

        try:
            parsed = json.loads(raw_response)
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

        raw = cls.call_chat_completion(messages, temperature=0.7, max_tokens=150, timeout=8)
        if raw:
            return raw.strip().replace('"', '')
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

                response = cls.call_chat_completion(messages, temperature=0.7, max_tokens=600, timeout=12)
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

