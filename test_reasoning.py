import unittest
from unittest.mock import MagicMock, patch

from agents.reasoning import ReasoningAgent


class TestReasoningAgent(unittest.TestCase):

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", False)
    def test_initialization_without_api_key(self, mock_local):
        agent = ReasoningAgent()

        self.assertFalse(agent.enabled)
        mock_local.assert_called_once()

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", False)
    def test_local_fallback(self, mock_local):
        mock_local.return_value.respond.return_value = "Local response"

        agent = ReasoningAgent()
        response = agent.respond("Hello")

        self.assertEqual(response, "Local response")
        mock_local.return_value.respond.assert_called_once()

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", False)
    def test_empty_prompt(self, mock_local):
        agent = ReasoningAgent()

        response = agent.respond("   ")

        self.assertEqual(response, "Please enter a message.")
        mock_local.return_value.respond.assert_not_called()

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", False)
    def test_local_fallback_error(self, mock_local):
        mock_local.return_value.respond.side_effect = RuntimeError(
            "Ollama is unavailable"
        )

        agent = ReasoningAgent()
        response = agent.respond("Hello")

        self.assertIn("Both Gemini and local Ollama", response)
        self.assertIn("Ollama is unavailable", response)

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", True)
    @patch("agents.reasoning.GOOGLE_API_KEY", "test-api-key")
    @patch("google.genai.Client")
    def test_gemini_success(
        self, mock_client, mock_local
    ):
        mock_result = MagicMock()
        mock_result.text = "Gemini response"

        mock_client.return_value.models.generate_content.return_value = (
            mock_result
        )

        agent = ReasoningAgent()
        response = agent.respond("Hello")

        self.assertTrue(agent.enabled)
        self.assertEqual(response, "Gemini response")
        mock_local.return_value.respond.assert_not_called()

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", True)
    @patch("agents.reasoning.GOOGLE_API_KEY", "test-api-key")
    def test_gemini_quota_error(self, mock_local):
        mock_local.return_value.respond.return_value = "Ollama response"

        with patch("google.genai.Client") as mock_client:
            mock_client.return_value.models.generate_content.side_effect = (
                Exception("429 quota exceeded")
            )

            agent = ReasoningAgent()
            response = agent.respond("Hello")

        self.assertEqual(response, "Ollama response")
        mock_local.return_value.respond.assert_called_once()

    @patch("agents.reasoning.LocalReasoningAgent")
    @patch("agents.reasoning.API_KEY_CONFIGURED", False)
    def test_empty_local_response_error(self, mock_local):
        mock_local.return_value.respond.return_value = ""

        agent = ReasoningAgent()
        response = agent.respond("Hello")

        self.assertEqual(response, "")


if __name__ == "__main__":
    unittest.main()
