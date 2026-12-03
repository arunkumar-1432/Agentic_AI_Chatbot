import time

from google.genai import types

from config.settings import (
    API_KEY_CONFIGURED,
    GOOGLE_API_KEY,
    GOOGLE_MODEL,
)
from agents.local_reasoning import LocalReasoningAgent


class ReasoningAgent:
    """Uses Gemini as the primary AI and Ollama as local fallback."""

    def __init__(self):
        self.client = None
        self.init_error = None

        # Initialize the local Ollama reasoning agent.
        self.local_reasoner = LocalReasoningAgent()

        # Initialize Gemini if an API key is configured.
        if API_KEY_CONFIGURED:
            try:
                from google import genai

                retry_options = types.HttpRetryOptions(
                    attempts=1,
                    initial_delay=1.0,
                    max_delay=8.0,
                    exp_base=2.0,
                    jitter=1.0,
                )

                http_options = types.HttpOptions(
                    retry_options=retry_options
                )

                self.client = genai.Client(
                    api_key=GOOGLE_API_KEY,
                    http_options=http_options,
                )

            except Exception as exc:
                self.init_error = str(exc)

    @property
    def enabled(self):
        """Return whether Gemini was initialized."""
        return self.client is not None

    def local_fallback(self, prompt, history=None, reason=None):
        """Generate a response using Ollama."""

        if reason:
            print(f"\nGemini unavailable: {reason}")
            print("Switching to local Ollama AI...")

        try:
            answer = self.local_reasoner.respond(
                str(prompt),
                history or [],
            )

            return answer

        except Exception as exc:
            return (
                "Both Gemini and local Ollama are currently unavailable.\n"
                f"Ollama error: {exc}\n"
                "Please check that Ollama is running."
            )

    def respond(self, prompt, history=None):
        """Generate a response using Gemini or Ollama."""

        prompt = str(prompt).strip()
        history = history or []

        if not prompt:
            return "Please enter a message."

        # If Gemini is not initialized, use Ollama.
        if not self.enabled:
            return self.local_fallback(
                prompt,
                history,
                reason=self.init_error or "Gemini API key is not configured.",
            )

        contents = []

        # Include previous conversation history.
        for item in history[-12:]:
            role = item.get("role", "user")
            content = str(item.get("content", ""))

            if not content or role not in ("user", "assistant"):
                continue

            contents.append(
                types.Content(
                    role="user" if role == "user" else "model",
                    parts=[types.Part.from_text(text=content)],
                )
            )

        # Add the current user message.
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            )
        )

        # Try Gemini for temporary errors.
        for attempt in range(3):
            try:
                result = self.client.models.generate_content(
                    model=GOOGLE_MODEL,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are a helpful, clear, beginner-friendly "
                            "AI assistant. Give concise, accurate answers."
                        ),
                        temperature=0.4,
                        max_output_tokens=800,
                    ),
                )

                answer = getattr(result, "text", None)

                if answer and answer.strip():
                    return answer.strip()

                return self.local_fallback(
                    prompt,
                    history,
                    reason="Gemini returned an empty response.",
                )

            except Exception as exc:
                message = str(exc).lower()
                winerror = getattr(exc, "winerror", None)

                # Quota and rate-limit errors:
                # Do not waste time retrying. Switch to Ollama.
                quota_error = (
                    "429" in message
                    or "resource_exhausted" in message
                    or "quota exceeded" in message
                    or "rate limit" in message
                    or "too many requests" in message
                )

                if quota_error:
                    return self.local_fallback(
                        prompt,
                        history,
                        reason="Gemini API quota or rate limit exceeded.",
                    )

                # Authentication errors.
                authentication_error = any(
                    word in message
                    for word in (
                        "401",
                        "api key",
                        "unauthorized",
                        "permission denied",
                    )
                )

                if authentication_error:
                    return self.local_fallback(
                        prompt,
                        history,
                        reason=(
                            "Gemini authentication failed. "
                            "Check your API key and permissions."
                        ),
                    )

                # Invalid model errors.
                model_error = (
                    "404" in message
                    or "not found" in message
                )

                if model_error:
                    return self.local_fallback(
                        prompt,
                        history,
                        reason=(
                            f"Gemini model '{GOOGLE_MODEL}' was not found. "
                            "Check your model configuration."
                        ),
                    )

                # Network connection errors.
                network_error = (
                    isinstance(exc, (ConnectionError, TimeoutError))
                    or winerror in (10053, 10054, 10060)
                    or any(
                        phrase in message
                        for phrase in (
                            "connection was aborted",
                            "connection reset",
                            "connection refused",
                            "connection error",
                            "network is unreachable",
                            "failed to establish a new connection",
                            "remote end closed connection",
                            "timed out",
                            "timeout",
                        )
                    )
                )

                # Temporary Gemini server errors.
                temporary_error = network_error or any(
                    code in message
                    for code in (
                        "500",
                        "502",
                        "503",
                        "504",
                        "unavailable",
                        "high demand",
                        "internal server error",
                    )
                )

                if temporary_error:
                    if attempt < 2:
                        print(
                            f"\nGemini temporary connection issue. "
                            f"Retrying attempt {attempt + 2}/3..."
                        )
                        time.sleep(1 + attempt * 2)
                        continue

                    return self.local_fallback(
                        prompt,
                        history,
                        reason="Gemini server or network is unavailable.",
                    )

                # Any other unexpected Gemini error.
                return self.local_fallback(
                    prompt,
                    history,
                    reason=f"Gemini returned an unexpected error: {exc}",
                )

        return self.local_fallback(
            prompt,
            history,
            reason="Gemini could not complete the request.",
        )
