from agents.reasoning import ReasoningAgent
from agents.supervisor import SupervisorAgent
from config.settings import MAX_MEMORY_MESSAGES
from memory.memory_manager import MemoryManager
from tools.calculator import calculate


class ChatbotOrchestrator:

    def __init__(self):
        self.reasoner = ReasoningAgent()
        self.supervisor = SupervisorAgent()
        self.memory = MemoryManager(MAX_MEMORY_MESSAGES)

    @property
    def ai_enabled(self):
        return self.reasoner.enabled

    def get_history(self):
        """Return the saved conversation history."""
        return self.memory.context()

    def clear_memory(self):
        """Clear conversation history from memory and JSON storage."""
        self.memory.clear()

    def run(self, message):
        """Process a user message and return the chatbot response."""

        message = str(message).strip()

        if not message:
            return "Please enter a message."

        if self.supervisor.route(message) == "calculator":
            try:
                answer = f"The answer is {calculate(message)}"

            except (ValueError, OverflowError) as exc:
                answer = str(exc)

        else:
            answer = self.reasoner.respond(
                message,
                self.memory.context()
            )

        self.memory.remember("user", message)
        self.memory.remember("assistant", answer)

        return answer
