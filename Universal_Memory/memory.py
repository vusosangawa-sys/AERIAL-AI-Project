
import json
import os
from datetime import datetime


class AerialMemory:

    CATEGORIES = {
        "personal",
        "project",
        "education",
        "technical",
        "general"
    }

    def __init__(self):
        self.memory_file = os.path.join(
            os.path.dirname(__file__),
            "memory.json"
        )

        self.data = self.load_memory()

    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, "r") as file:
                data = json.load(file)

            return data if isinstance(data, dict) else {}

        return {}

    def save_memory(self):
        temporary_file = self.memory_file + ".tmp"

        with open(temporary_file, "w") as file:
            json.dump(self.data, file, indent=4)

        os.replace(temporary_file, self.memory_file)



    def classify(self, key):
        key = key.lower()

        categories = {
            "project": [
                "project", "aerial", "nexus", "noluv"
            ],
            "education": [
                "university", "course", "degree",
                "school", "exam", "study"
            ],
            "technical": [
                "programming", "python", "hardware",
                "software", "robotics", "computer"
            ],
            "personal": [
                "favourite", "favorite", "name",
                "preference", "hobby"
            ]
        }
        for category, keywords in categories.items():
            if any(word in key for word in keywords):
                return category

        return "general"

    def remember(self, key, value, category=None):
        if category is None:
            category = self.classify(key)
        if category not in self.CATEGORIES:
            category = "general"

        old = self.data.get(key)

        self.data[key] = {
            "value": value,
            "category": category,
            "created": (
                old.get("created", datetime.now().isoformat())
                if isinstance(old, dict)
                else datetime.now().isoformat()
            ),
            "updated": datetime.now().isoformat()
        }

        self.save_memory()

    def recall(self, key):
        item = self.data.get(key, "Information not found")

        if isinstance(item, dict):
            return item.get("value", "Information not found")

        return item

    def recall_details(self, key):
        return self.data.get(key)

    def search(self, query):
        query = query.lower()

        return {
            key: item
            for key, item in self.data.items()
            if query in key.lower()
            or (
                isinstance(item, dict)
                and query in str(item.get("value", "")).lower()
            )
            or (
                isinstance(item, str)
                and query in item.lower()
            )
        }


if __name__ == "__main__":
    memory = AerialMemory()

    memory.remember(
        "project_name",
        "AERIAL AI",
        "project"
    )

    print("Project:", memory.recall("project_name"))
    print("Details:", memory.recall_details("project_name"))
