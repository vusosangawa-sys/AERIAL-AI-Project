from Intelligence.reference import AerialReference
from Intelligence.topic import AerialTopic
from Intelligence.intent import AerialIntent
import unittest

from Intelligence.conversation import AerialConversation
from Universal_Memory.memory import AerialMemory


class TestAerialConversation(unittest.TestCase):
    def test_topic_engine_integration(self):
        self.assertIsInstance(
            self.aerial.topic_engine,
            AerialTopic
        )

        self.assertEqual(
            self.aerial.detect_topic("I want to build a robot"),
            "robotics"
        )
    def test_intent_engine_integration(self):
        self.assertIsInstance(
            self.aerial.intent_engine,
            AerialIntent
        )

        self.assertEqual(
            self.aerial.detect_intent("What motors do we need?"),
            "question"
        )
    def setUp(self):
        self.memory = AerialMemory()
        self.aerial = AerialConversation(self.memory)

    def test_robotics_topic_detection(self):
        self.assertEqual(
            self.aerial.detect_topic("I want to build a robot"),
            "robotics"
        )

    def test_programming_topic_detection(self):
        self.assertEqual(
            self.aerial.detect_topic("Teach me Python programming"),
            "programming"
        )

    def test_question_intent_detection(self):
        self.assertEqual(
            self.aerial.detect_intent("What sensors do robots need?"),
            "question"
        )

    def test_sensor_reference_detection(self):
        self.assertEqual(
            self.aerial.detect_reference("What sensors do robots need?"),
            "sensors"
        )

    def test_conversation_history(self):
        self.aerial.respond("I want to build a robot")

        history = self.aerial.context.get_recent_messages()

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "Master")
        self.assertEqual(history[1]["role"], "AERIAL")

    def test_topic_memory(self):
        self.aerial.respond("Teach me robotics")

        self.assertEqual(
            self.aerial.context.current_topic,
            "robotics"
        )

    def test_context_clearing(self):
        self.aerial.respond("Teach me robotics")
        self.aerial.context.clear()

        self.assertIsNone(self.aerial.context.current_topic)
        self.assertEqual(
            len(self.aerial.context.get_recent_messages()),
            0
        )


    def test_multiple_reference_extraction(self):
        references = self.aerial.reference_engine.extract(
            "What sensors and motors does a robot need?"
        )

        self.assertEqual(
            references,
            ["sensors", "motors", "robot"]
        )

    def test_ambiguous_reference_analysis(self):
        result = self.aerial.reference_engine.analyze(
            "Why does it need them?",
            ["sensors", "motors"]
        )

        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(
            result["candidates"],
            ["sensors", "motors"]
        )

    def test_clarification_memory(self):
        self.aerial.context.set_pending_clarification(
            ["sensors", "motors"],
            "robotics"
        )

        pending = (
            self.aerial.context.get_pending_clarification()
        )

        self.assertEqual(
            pending["candidates"],
            ["sensors", "motors"]
        )

        self.assertEqual(pending["topic"], "robotics")

    def test_clarification_memory_clearing(self):
        self.aerial.context.set_pending_clarification(
            ["sensors", "motors"],
            "robotics"
        )

        self.aerial.context.clear_pending_clarification()

        self.assertIsNone(
            self.aerial.context.get_pending_clarification()
        )

    def test_conversation_tracks_multiple_components(self):
        reply = self.aerial.respond(
            "What sensors and motors does a robot need?"
        )

        references = self.aerial.context.get_references()

        self.assertIn("sensors", references)
        self.assertIn("motors", references)

        self.assertIsNone(
            self.aerial.context.get_pending_clarification()
        )

        self.assertIn("sensors", reply.lower())
        self.assertIn("motors", reply.lower())

    def test_pronoun_with_multiple_references_requests_clarification(self):
        self.aerial.respond(
            "What sensors and motors does a robot need?"
        )

        reply = self.aerial.respond(
            "Why does it need them?"
        )

        pending = (
            self.aerial.context.get_pending_clarification()
        )

        self.assertIsNotNone(pending)
        self.assertIn("sensors", pending["candidates"])
        self.assertIn("motors", pending["candidates"])

        self.assertIn("do you mean", reply.lower())

    def test_user_can_resolve_component_clarification(self):
        self.aerial.respond(
            "What sensors and motors does a robot need?"
        )

        self.aerial.respond(
            "Why does it need them?"
        )

        reply = self.aerial.respond("The sensors")

        self.assertIsNone(
            self.aerial.context.get_pending_clarification()
        )

        self.assertIn(
            "sensors",
            self.aerial.context.get_references()
        )

        self.assertIn("sensors", reply.lower())
    def test_singular_pronoun_uses_most_recent_reference(self):
        result = self.aerial.reference_engine.analyze(
            "How does it work?",
            ["sensors", "motors"]
        )

        self.assertEqual(result["status"], "resolved")
        self.assertEqual(result["reference"], "motors")

    def test_topic_switch_clears_old_references(self):
        self.aerial.respond(
            "What sensors and motors does a robot need?"
        )

        self.aerial.respond(
            "Teach me Python programming"
        )

        self.assertEqual(
            self.aerial.context.current_topic,
            "programming"
        )

        self.assertEqual(
            self.aerial.context.get_references(),
            []
        )
if __name__ == "__main__":
    unittest.main()

