
import json
import os
from pathlib import Path

from core.state import ConversationState


class MemoryManager:
    """Manages conversation memory with JSON file persistence."""

    def __init__(self, limit=12, storage_path=None):
        self.state = ConversationState()
        self.limit = limit

        # Store the conversation history inside the memory folder.
        self.storage_path = (
            Path(storage_path)
            if storage_path
            else Path(__file__).with_name("chat_history.json")
        )

        self.load()

    def load(self):
        """Load conversation history from the JSON file."""
        if not self.storage_path.exists():
            self.state.messages = []
            return

        try:
            with self.storage_path.open("r", encoding="utf-8") as file:
                messages = json.load(file)

            if not isinstance(messages, list):
                raise ValueError("Invalid conversation history format.")

            valid_messages = []

            for message in messages:
                if (
                    isinstance(message, dict)
                    and isinstance(message.get("role"), str)
                    and isinstance(message.get("content"), str)
                ):
                    valid_messages.append({
                        "role": message["role"],
                        "content": message["content"]
                    })

            self.state.messages = valid_messages[-self.limit:]

        except (json.JSONDecodeError, OSError, ValueError) as exc:
            raise RuntimeError(
                f"Could not load conversation history: {exc}"
            ) from exc

    def save(self):
        """Save conversation history to the JSON file."""
        self.storage_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = self.storage_path.with_name(
            self.storage_path.name + ".tmp"
        )

        try:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(
                    self.state.messages,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            os.replace(temp_path, self.storage_path)

        finally:
            if temp_path.exists():
                temp_path.unlink()

    def remember(self, role, content):
        """Add a message and persist the updated history."""
        self.state.messages.append({
            "role": role,
            "content": content
        })

        self.state.messages = self.state.messages[-self.limit:]

        self.save()

    def context(self):
        """Return the current conversation history."""
        return self.state.messages[-self.limit:]

    def clear(self):
        """Clear both in-memory and saved conversation history."""
        self.state.messages.clear()
        self.save()
