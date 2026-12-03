import unittest
from unittest.mock import MagicMock, patch

from core.orchestrator import ChatbotOrchestrator


class TestChatbotOrchestrator(unittest.TestCase):

    @patch("core.orchestrator.MemoryManager")
    @patch("core.orchestrator.SupervisorAgent")
    @patch("core.orchestrator.ReasoningAgent")
    def setUp(self, mock_reasoning, mock_supervisor, mock_memory):
        self.mock_reasoner = mock_reasoning.return_value
        self.mock_supervisor_instance = mock_supervisor.return_value
        self.mock_memory_instance = mock_memory.return_value

        self.mock_reasoner.enabled = True
        self.mock_memory_instance.context.return_value = []

        self.orchestrator = ChatbotOrchestrator()

    def test_empty_message(self):
        result = self.orchestrator.run("   ")

        self.assertEqual(result, "Please enter a message.")
        self.mock_supervisor_instance.route.assert_not_called()
        self.mock_memory_instance.remember.assert_not_called()

    def test_calculator_routing(self):
        self.mock_supervisor_instance.route.return_value = "calculator"

        with patch("core.orchestrator.calculate", return_value=100):
            result = self.orchestrator.run("50 + 50")

        self.assertEqual(result, "The answer is 100")
        self.mock_memory_instance.remember.assert_any_call("user", "50 + 50")
        self.mock_memory_instance.remember.assert_any_call(
            "assistant", "The answer is 100"
        )

    def test_reasoning_routing(self):
        self.mock_supervisor_instance.route.return_value = "reasoning"
        self.mock_reasoner.respond.return_value = "Hello!"

        result = self.orchestrator.run("Hello")

        self.assertEqual(result, "Hello!")
        self.mock_reasoner.respond.assert_called_once_with("Hello", [])

    def test_clear_memory(self):
        self.orchestrator.clear_memory()

        self.mock_memory_instance.clear.assert_called_once()

    def test_get_history(self):
        expected_history = [
            {"role": "user", "content": "Hello"}
        ]
        self.mock_memory_instance.context.return_value = expected_history

        result = self.orchestrator.get_history()

        self.assertEqual(result, expected_history)

    def test_ai_enabled(self):
        self.assertTrue(self.orchestrator.ai_enabled)


if __name__ == "__main__":
    unittest.main(verbosity=2)
