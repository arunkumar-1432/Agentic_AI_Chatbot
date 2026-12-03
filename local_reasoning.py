import json
import urllib.request
import urllib.error


class LocalReasoningAgent:
    """Provides local AI responses using Ollama."""

    def __init__(
        self,
        model="llama3.2:3b",
        host="http://localhost:11434"
    ):
        self.model = model
        self.host = host.rstrip("/")

    def respond(self, message, history=None):
        """Generate a response using the local Ollama model."""

        messages = []

        # Include previous conversation context.
        if history:
            for item in history:
                role = item.get("role")
                content = item.get("content")

                if role in ("user", "assistant") and isinstance(content, str):
                    messages.append({
                        "role": role,
                        "content": content
                    })

        # Add the current message if it is not already the last message.
        if (
            not messages
            or messages[-1]["role"] != "user"
            or messages[-1]["content"] != message
        ):
            messages.append({
                "role": "user",
                "content": message
            })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            f"{self.host}/api/chat",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result.get("message", {}).get("content", "").strip()

            if not answer:
                raise RuntimeError("Ollama returned an empty response.")

            return answer

        except urllib.error.URLError as exc:
            raise RuntimeError(
                "Could not connect to Ollama. "
                "Make sure Ollama is running."
            ) from exc

        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            raise RuntimeError(
                f"Invalid response received from Ollama: {exc}"
            ) from exc
