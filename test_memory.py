import json
import tempfile
import unittest
from pathlib import Path

from memory.memory_manager import MemoryManager


class TestMemoryManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "history.json"
        self.memory = MemoryManager(
            limit=4,
            storage_path=self.storage_path
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_remember_and_save(self):
        self.memory.remember("user", "Hello")

        self.assertTrue(self.storage_path.exists())

        saved = json.loads(
            self.storage_path.read_text(encoding="utf-8")
        )
        self.assertEqual(saved[0]["content"], "Hello")

    def test_load_existing_history(self):
        self.memory.remember("user", "Hello")

        new_memory = MemoryManager(
            limit=4,
            storage_path=self.storage_path
        )

        self.assertEqual(
            new_memory.context()[0]["content"],
            "Hello"
        )

    def test_message_limit(self):
        for number in range(6):
            self.memory.remember("user", f"Message {number}")

        self.assertEqual(len(self.memory.context()), 4)
        self.assertEqual(
            self.memory.context()[0]["content"],
            "Message 2"
        )

    def test_clear_memory(self):
        self.memory.remember("user", "Hello")
        self.memory.clear()

        self.assertEqual(self.memory.context(), [])
        self.assertEqual(
            json.loads(self.storage_path.read_text(encoding="utf-8")),
            []
        )

    def test_corrupted_json(self):
        self.storage_path.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        with self.assertRaises(RuntimeError):
            MemoryManager(
                limit=4,
                storage_path=self.storage_path
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
