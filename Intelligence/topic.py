
class AerialTopic:

    def detect(self, text):
        text = text.lower().strip()

        if any(word in text for word in [
            "robot", "robotics",
            "sensor", "ultrasonic", "infrared",
            "distance sensor", "motion sensor",
            "motor", "dc motor", "servo", "stepper",
            "encoder", "controller", "microcontroller",
            "actuator", "arduino", "hc-sr04", "hc sr04",
            "pir sensor"
        ]):
            return "robotics"

        if any(word in text for word in [
            "python", "programming", "coding", "code"
        ]):
            return "programming"

        return None
