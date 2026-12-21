"""
LLM Client (Shared)
-------------------
One small, reusable class that sends chat requests to an AI provider using the
OpenAI-compatible "chat completions" format. Google Gemini supports the same
format, so this single class works for both Gemini and OpenAI.

It is used by AIService, with the key from the project's .env file.

Reliability rules (how errors are handled):
  - busy / overloaded (HTTP 500, 502, 503, 504) -> retry with exponential backoff (1s, 2s),
    then switch to the next (backup) model
  - rate limited (HTTP 429, per-minute)          -> same as busy
  - quota exceeded (HTTP 429, daily/billing)     -> do NOT retry, switch to backup model
  - model retired / not found (HTTP 404)         -> do NOT retry, switch to backup model
  - invalid API key (HTTP 401/403 or 400 key msg)-> STOP (no model can work with a bad key)
  - no internet (DNS / connection error)         -> STOP (no model can be reached)
  - timeout (model hangs)                        -> do NOT retry it, switch to backup model
  - every call has a total time budget, so it never retries endlessly

Only the Python standard library is used (urllib), so there is nothing extra to install.
"""

import json
import time
import socket
import urllib.request
import urllib.error


GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
OPENAI_ENDPOINT = "https://api.openai.com/v1/chat/completions"

# Error categories (simple strings, easy to log and to show in tests)
OK = "ok"
BUSY = "busy"
RATE_LIMITED = "rate_limited"
QUOTA_EXCEEDED = "quota_exceeded"
INVALID_KEY = "invalid_api_key"
MODEL_RETIRED = "model_retired"
BAD_REQUEST = "bad_request"
TIMEOUT = "timeout"
NETWORK_ERROR = "network_error"
EMPTY_RESPONSE = "empty_response"
NOT_CONFIGURED = "not_configured"

# Errors where waiting a moment and trying the SAME model again can help
RETRYABLE_ERRORS = (BUSY, RATE_LIMITED)

# Errors where trying ANY other model is pointless, so we stop immediately
STOP_ERRORS = (INVALID_KEY, NETWORK_ERROR)


class ChatResult:
    """Simple result object: either text (success) or an error category."""

    def __init__(self, text=None, model=None, error=None, detail=""):
        self.text = text          # The AI's answer (None on failure)
        self.model = model        # Which model produced the answer / failed last
        self.error = error        # One of the error categories above (None on success)
        self.detail = detail      # Short technical message for logs (never contains the key)

    @property
    def ok(self):
        return bool(self.text) and self.error is None


class ChatCompletionClient:
    """Sends chat requests, with retries and backup models."""

    def __init__(self, api_key, models, endpoint=GEMINI_ENDPOINT, is_gemini=True,
                 max_retries=2, base_delay=1.0, attempt_timeout=20, log_prefix="[LLMClient]"):
        self.api_key = (api_key or "").strip()
        # Remove empty names and duplicates, but keep the order (primary first)
        self.models = []
        for name in models:
            name = (name or "").strip()
            if name and name not in self.models:
                self.models.append(name)
        self.endpoint = endpoint
        self.is_gemini = is_gemini
        self.max_retries = max_retries          # retries per model for busy/timeout errors
        self.base_delay = base_delay            # first backoff wait in seconds (then doubles)
        self.attempt_timeout = attempt_timeout  # max seconds for ONE HTTP request
        self.log_prefix = log_prefix

    # ------------------------------------------------------------------ #
    # Public method
    # ------------------------------------------------------------------ #
    def chat(self, messages, temperature=0.7, max_tokens=1200, json_mode=False, time_budget=30):
        """
        Ask the AI. Tries each model in order until one answers.
        time_budget = the maximum total seconds this whole call may take.
        Returns a ChatResult.
        """
        if not self.api_key or not self.models:
            return ChatResult(error=NOT_CONFIGURED, detail="API key or model list is missing")

        deadline = time.monotonic() + time_budget
        last_result = ChatResult(error=NOT_CONFIGURED)

        for model in self.models:
            retries_used = 0
            # Gemini: turn hidden "thinking" off so short answers are not left empty.
            # Some newer models refuse this setting; then we resend without it.
            thinking_off = self.is_gemini

            while True:
                remaining = deadline - time.monotonic()
                if remaining < 2:
                    self._log(f"time budget used up after model '{model}'")
                    if last_result.error is None or last_result.error == NOT_CONFIGURED:
                        last_result = ChatResult(model=model, error=TIMEOUT, detail="time budget used up")
                    return last_result

                # One attempt may use at most half of the total budget, so a hanging
                # model always leaves time for the backup model.
                attempt_limit = min(self.attempt_timeout, remaining, max(6, time_budget / 2))
                result = self._send_once(model, messages, temperature, max_tokens, json_mode,
                                         timeout=attempt_limit, thinking_off=thinking_off)
                if result.ok:
                    return result
                last_result = result
                self._log(f"model '{model}' failed: {result.error} - {result.detail}")

                # Model does not accept "thinking off" -> resend the same request without it
                if result.error == BAD_REQUEST and thinking_off and "thinking" in result.detail.lower():
                    thinking_off = False
                    continue

                # Bad key or no internet: no other model can help, stop now
                if result.error in STOP_ERRORS:
                    return result

                # Temporary problem: wait (1s, then 2s) and try the same model again
                if result.error in RETRYABLE_ERRORS and retries_used < self.max_retries:
                    wait_seconds = self.base_delay * (2 ** retries_used)
                    retries_used += 1
                    time.sleep(min(wait_seconds, max(0, deadline - time.monotonic() - 2)))
                    continue

                # Otherwise (retired model, quota used up, timeout, retries finished) -> next model
                break

        return last_result

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _send_once(self, model, messages, temperature, max_tokens, json_mode, timeout, thinking_off):
        """Make exactly ONE HTTP request to the provider. Returns a ChatResult."""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        if thinking_off:
            payload["reasoning_effort"] = "none"

        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "SmartStudyPlanner/2026",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as http_error:
            return self._classify_http_error(model, http_error)
        except (socket.timeout, TimeoutError):
            return ChatResult(model=model, error=TIMEOUT, detail=f"no answer within {timeout:.0f}s")
        except urllib.error.URLError as url_error:
            if isinstance(url_error.reason, (socket.timeout, TimeoutError)):
                return ChatResult(model=model, error=TIMEOUT, detail=f"no answer within {timeout:.0f}s")
            return ChatResult(model=model, error=NETWORK_ERROR, detail=f"cannot reach AI server ({url_error.reason})")
        except (ValueError, OSError) as other_error:
            return ChatResult(model=model, error=NETWORK_ERROR, detail=self._redact(str(other_error))[:200])

        # Read the answer text from the standard response format
        choices = body.get("choices") or []
        text = ""
        if choices:
            text = (choices[0].get("message") or {}).get("content") or ""
        if not text.strip():
            return ChatResult(model=model, error=EMPTY_RESPONSE, detail="provider returned no text")
        return ChatResult(text=text, model=model)

    def _classify_http_error(self, model, http_error):
        """Turn an HTTP error from the provider into one of our error categories."""
        code = http_error.code
        message = ""
        try:
            raw = http_error.read().decode("utf-8")
            data = json.loads(raw)
            # Gemini sends a list: [{"error": {...}}]; OpenAI sends {"error": {...}}
            if isinstance(data, list) and data:
                data = data[0]
            message = (data.get("error") or {}).get("message", "") if isinstance(data, dict) else ""
        except Exception:
            message = ""
        message = self._redact(message)[:200]
        lower = message.lower()

        if code in (401, 403) or "api key" in lower:
            category = INVALID_KEY
        elif code == 404:
            category = MODEL_RETIRED
        elif code == 429:
            # Daily / billing quota cannot be fixed by waiting a few seconds
            if "per day" in lower or "perday" in lower or "billing" in lower or "current quota" in lower:
                category = QUOTA_EXCEEDED
            else:
                category = RATE_LIMITED
        elif code in (500, 502, 503, 504):
            category = BUSY
        else:
            category = BAD_REQUEST
        return ChatResult(model=model, error=category, detail=f"HTTP {code}: {message}")

    def _redact(self, text):
        """Make sure the API key can never appear in a log line."""
        if self.api_key and text:
            text = text.replace(self.api_key, "***")
        return text

    def _log(self, message):
        print(f"{self.log_prefix} {self._redact(message)}", flush=True)
