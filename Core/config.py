class AerialConfig:
    def __init__(self):
        self.name = "AERIAL"
        self.version = "0.1.0"
        self.developer = "Aerial Black"

        self.language = ["English", "Chichewa"]

        self.development_stage = "Foundation"

        self.modules = {
            "identity": True,
            "memory": False,
            "voice": False,
            "engineering": False,
            "robotics": False,
            "music": False
        }

    def display(self):
        print("=== AERIAL CONFIGURATION ===")
        print(f"Name: {self.name}")
        print(f"Version: {self.version}")
        print(f"Stage: {self.development_stage}")
        print(f"Languages: {', '.join(self.language)}")


if __name__ == "__main__":
    config = AerialConfig()
    config.display()
