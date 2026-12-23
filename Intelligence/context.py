
from collections import deque
from datetime import datetime


class AerialContext:

    def __init__(self, max_messages=10):
        self.history = deque(maxlen=max_messages)

        self.current_topic = None
        self.last_intent = None
        self.last_reference = None

        self.active_references = []
        self.reference_history = deque(maxlen=20)

        self.pending_clarification = None

        self.updated_at = None

    def add_message(self, role, message):
        entry = {
            "role": role,
            "message": message,
            "time": datetime.now().isoformat(timespec="seconds")
        }

        self.history.append(entry)
        self.updated_at = entry["time"]

    def set_topic(self, topic):

        if self.current_topic != topic:
            self.last_reference = None
            self.active_references.clear()
            self.clear_pending_clarification()

        self.current_topic = topic
    def set_intent(self, intent):
        self.last_intent = intent

    def set_reference(self, reference):

        if not reference:
            return

        self.last_reference = reference

        if reference in self.active_references:
            self.active_references.remove(reference)

        self.active_references.append(reference)
        self.reference_history.append(reference)

    def get_references(self):
        return list(self.active_references)

    def set_pending_clarification(self, candidates, topic=None):
        self.pending_clarification = {
            "candidates": list(candidates),
            "topic": topic
        }

    def get_pending_clarification(self):
        return self.pending_clarification

    def clear_pending_clarification(self):
        self.pending_clarification = None

    def get_recent_messages(self):
        return list(self.history)

    def get_context(self):
        return {
            "current_topic": self.current_topic,
            "last_intent": self.last_intent,
            "last_reference": self.last_reference,
            "active_references": self.get_references(),
            "reference_history": list(self.reference_history),
            "pending_clarification": self.pending_clarification,
            "recent_messages": self.get_recent_messages(),
            "updated_at": self.updated_at
        }

    def clear(self):
        self.history.clear()
        self.current_topic = None
        self.last_intent = None
        self.last_reference = None

        self.active_references.clear()
        self.reference_history.clear()

        self.clear_pending_clarification()

        self.updated_at = None
