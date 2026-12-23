
import re


class AerialMemoryHandler:

    def __init__(self, memory):
        self.memory = memory

    def normalize_key(self, key):
        key = re.sub(r"[^\w\s]", "", key.lower())
        key = re.sub(r"\s+", "_", key.strip())

        if key.startswith("my_"):
            key = key[3:]

        return key

    def handle(self, text):
        text = text.strip()

        # List stored information
        if re.fullmatch(
            r"(?:what do you remember|list memories|show memories)",
            text,
            re.IGNORECASE
        ):
            if not self.memory.data:
                return "I don't have any saved information yet."

            items = [
                f"{key.replace('_', ' ')}: {value}"
                for key, value in self.memory.data.items()
            ]

            return "Here's what I remember:\n" + "\n".join(items)

        # Forget information
        match = re.fullmatch(
            r"forget(?: that)?\s+(.+)",
            text,
            re.IGNORECASE
        )

        if match:
            key = self.normalize_key(match.group(1))

            if key in self.memory.data:
                del self.memory.data[key]
                self.memory.save_memory()
                return f"I've forgotten {key.replace('_', ' ')}."

            return "I couldn't find that information in my memory."

        # Remember or update information
        match = re.fullmatch(

r"(?:remember|update)(?: that)?\s+(.+?)\s+(?:is|are|=|to)\s+(.+?)[.!]?",
            text,
            re.IGNORECASE
        )

        if match:
            key = self.normalize_key(match.group(1))
            value = match.group(2).strip()

            existed = key in self.memory.data

            self.memory.remember(key, value)

            if existed:
                return f"I've updated {key.replace('_', ' ')} to {value}."

            return f"I'll remember that {key.replace('_', ' ')} is {value}."

        # Recall personal information
        match = re.fullmatch(
            r"(?:what is|what's|whats|tell me)\s+"
            r"(?:my\s+)(.+?)[?!.]*",
            text,
            re.IGNORECASE
        )

        if match:
            key = self.normalize_key(match.group(1))
            value = self.memory.recall(key)

            if value != "Information not found":
                return f"Your {key.replace('_', ' ')} is {value}."

            return f"I don't have {key.replace('_', ' ')} saved."
