import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import URLError

from agents.local_reasoning import LocalReasoningAgent


class TestLocalReasoningAgent(unittest.TestCase):

    def setUp(self):
        self.agent = LocalReasoningAgent()

    @patch("agents.local_reasoning.urllib.request.urlopen")
    def test_successful_response(self, mock_urlopen):
        response_data = {
            "message": {
                "content": "Hello from Ollama!"
            }
        }

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            response_data
        ).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response

        result = self.agent.respond("Hello")

        self.assertEqual(result, "Hello from Ollama!")
        mock_urlopen.assert_called_once()

    @patch("agents.local_reasoning.urllib.request.urlopen")
    def test_conversation_history_is_sent(self, mock_urlopen):
        response_data = {
            "message": {
                "content": "History received"
            }
        }

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            response_data
        ).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response

        history = [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello"}
        ]

        self.agent.respond("How are you?", history)

        request = mock_urlopen.call_args[0][0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(len(payload["messages"]), 3)
        self.assertEqual(
            payload["messages"][-1]["content"],
            "How are you?"
        )

    @patch("agents.local_reasoning.urllib.request.urlopen")
    def test_empty_response_raises_error(self, mock_urlopen):
        response_data = {
            "message": {
                "content": ""
            }
        }

        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            response_data
        ).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = mock_response

        with self.assertRaises(RuntimeError):
            self.agent.respond("Hello")

    @patch("agents.local_reasoning.urllib.request.urlopen")
    def test_connection_error(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Connection refused")

        with self.assertRaises(RuntimeError):
            self.agent.respond("Hello")

    @patch("agents.local_reasoning.urllib.request.urlopen")
    def test_invalid_json_response(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"{invalid json"

        mock_urlopen.return_value.__enter__.return_value = mock_response

        with self.assertRaises(RuntimeError):
            self.agent.respond("Hello")


if __name__ == "__main__":
    unittest.main(verbosity=2)
