import unittest

from Intelligence.response import AerialResponse


class TestAerialResponse(unittest.TestCase):

    def setUp(self):
        self.engine = AerialResponse()

    def test_function_question(self):
        self.assertEqual(
            self.engine.detect_question_type("What does it do"),
            "function"
        )

    def test_purpose_question(self):
        self.assertEqual(
            self.engine.detect_question_type("Why are they important"),
            "purpose"
        )

    def test_typo_normalization(self):
        self.assertEqual(
            self.engine.detect_question_type("Why is it importent"),
            "purpose"
        )

    def test_process_question(self):
        self.assertEqual(
            self.engine.detect_question_type("How does it work"),
            "process"
        )

    def test_classification_question(self):
        self.assertEqual(
            self.engine.detect_question_type("What types exist"),
            "classification"
        )

    def test_example_question(self):
        self.assertEqual(
            self.engine.detect_question_type("Give me an example"),
            "example"
        )

    def test_comparison_question(self):
        self.assertEqual(
            self.engine.detect_question_type(
                "Compare distance and motion sensors"
            ),
            "comparison"
        )

    def test_sensor_function_answer(self):
        answer = self.engine.generate(
            "function", "sensors", "robotics"
        )
        self.assertIsNotNone(answer)
        self.assertIn("information", answer.lower())

    def test_sensor_purpose_answer(self):
        answer = self.engine.generate(
            "purpose", "sensors", "robotics"
        )
        self.assertIsNotNone(answer)
        self.assertIn("controller", answer.lower())

    def test_dynamic_sensor_comparison(self):
        answer = self.engine.compare_items(
            "Compare distance and motion sensors"
        )
        self.assertIsNotNone(answer)
        self.assertIn("distance sensor", answer.lower())
        self.assertIn("motion sensor", answer.lower())

    def test_incomplete_comparison(self):
        answer = self.engine.compare_items(
            "Compare distance sensors"
        )
        self.assertIsNone(answer)

    def test_unknown_reference(self):
        answer = self.engine.generate(
            "function", "unknown_component", "robotics"
        )
        self.assertIsNone(answer)


if __name__ == "__main__":
    unittest.main()
