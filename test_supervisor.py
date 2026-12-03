import unittest

from agents.supervisor import SupervisorAgent


class TestSupervisorAgent(unittest.TestCase):

    def setUp(self):
        self.supervisor = SupervisorAgent()

    def test_routes_basic_arithmetic(self):
        self.assertEqual(
            self.supervisor.route("25 + 15"),
            "calculator"
        )

    def test_routes_natural_language_addition(self):
        self.assertEqual(
            self.supervisor.route("add 10 and 20"),
            "calculator"
        )

    def test_routes_natural_language_subtraction(self):
        self.assertEqual(
            self.supervisor.route("subtract 5 from 15"),
            "calculator"
        )

    def test_routes_division(self):
        self.assertEqual(
            self.supervisor.route("divide 20 by 4"),
            "calculator"
        )

    def test_routes_general_question(self):
        self.assertEqual(
            self.supervisor.route("What is artificial intelligence?"),
            "reasoning"
        )

    def test_routes_invalid_arithmetic_to_reasoning(self):
        self.assertEqual(
            self.supervisor.route("25 +"),
            "reasoning"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
