
import re


class AerialReference:

    def __init__(self):
        self.last_reference = None

        self.references = {
            "ultrasonic_sensor": [
                "ultrasonic sensor", "ultrasonic sensors",
                "hc-sr04", "hc sr04"
            ],
            "infrared_sensor": [
                "infrared sensor", "infrared sensors",
                "ir sensor", "ir sensors"
            ],
            "encoder": [
                "encoder", "encoders",
                "rotary encoder", "rotary encoders",
                "incremental encoder", "incremental encoders"
            ],
            "distance_sensor": [
                "distance sensor", "distance sensors",
                "distance detector", "distance detectors"
            ],
            "motion_sensor": [
                "motion sensor", "motion sensors",
                "pir sensor", "pir sensors"
            ],
            "temperature_sensor": [
                "temperature sensor", "temperature sensors"
            ],
            "sensors": [
                "sensor", "sensors", "object detection sensor"
            ],
            "dc_motor": [
                "dc motor", "dc motors",
                "electric motor", "electric motors",
                "geared dc motor", "geared dc motors"
            ],
            "servo_motor": [
                "servo motor", "servo motors"
            ],
            "stepper_motor": [
                "stepper motor", "stepper motors"
            ],
            "motors": [
                "motor", "motors"
            ],
            "microcontroller": [
                "microcontroller", "microcontrollers",
                "microcontroller unit"
            ],
            "controller": [
                "controller", "controllers",
                "brain", "control unit"
            ],
            "mechanical_structure": [
                "mechanical structure", "chassis",
                "frame", "body", "robot frame",
                "robot chassis"
            ],
            "software": [
                "software", "program", "programming",
                "python", "code", "coding"
            ],
            "actuators": [
                "actuator", "actuators"
            ],
            "electronics": [
                "circuit", "circuits", "voltage",
                "current", "electronic circuit",
                "electronic circuits"
            ],
            "robot": [
                "robot", "robots", "machine", "machines"
            ]
        }

        self.pronouns = [
            "it", "they", "them", "this",
            "these", "those", "that"
        ]

        self.priority = list(self.references.keys())

    def normalize_text(self, text):
        text = text.lower().strip()
        text = re.sub(r"[^\w\s-]", " ", text)
        text = re.sub(r"\s+", " ", text)

        return text



    def extract(self, text):
        text = self.normalize_text(text)

        found = []

        for reference in self.priority:
            keywords = self.references[reference]

            for keyword in sorted(
                keywords,
                key=len,
                reverse=True
            ):
                pattern = r"\b" + re.escape(keyword) + r"\b"

                if re.search(pattern, text):
                    found.append(reference)
                    break

        return found

    def detect_specific(self, text):
        text = self.normalize_text(text)

        specific_references = {
            "ultrasonic_sensor": [
                "ultrasonic sensor",
                "ultrasonic sensors",
                "hc-sr04",
                "hc sr04"
            ],
            "infrared_sensor": [
                "infrared sensor",
                "infrared sensors",
                "ir sensor",
                "ir sensors"
            ],
            "distance_sensor": [
                "distance sensor",
                "distance sensors"
            ],
            "motion_sensor": [
                "motion sensor",
                "motion sensors",
                "pir sensor",
                "pir sensors"
            ],
            "encoder": [
                "encoder",
                "encoders",
                "rotary encoder",
                "incremental encoder"
            ],
            "dc_motor": [
                "dc motor",
                "dc motors",
                "geared dc motor"
            ],
            "servo_motor": [
                "servo motor",
                "servo motors"
            ],
            "stepper_motor": [
                "stepper motor",
                "stepper motors"
            ],
            "microcontroller": [
                "microcontroller",
                "microcontrollers"
            ]
        }

        for reference, keywords in specific_references.items():

            for keyword in keywords:

                if re.search(
                    r"\b" + re.escape(keyword) + r"\b",
                    text
                ):
                    return reference

        return None

    def get_component_references(self, references):
        return [
            reference
            for reference in references
            if reference != "robot"
        ]

    def detect_explicit(self, text):
        found = self.extract(text)
        components = self.get_component_references(found)

        if components:
            return components[0]

        if found:
            return found[0]

        return None

    def analyze(self, text, active_references=None):
        active_references = active_references or []

        found = self.extract(text)
        components = self.get_component_references(found)

        if components:
            self.last_reference = components[0]

            if len(components) == 1:
                return {
                    "status": "resolved",
                    "reference": components[0],
                    "candidates": components
                }

            return {
                "status": "multiple",
                "reference": None,
                "candidates": components
            }

        words = self.normalize_text(text).split()

        singular_pronouns = [
            "it", "its", "this", "that"
        ]

        plural_pronouns = [
            "they", "them", "their",
            "theirs", "these", "those"
        ]
        has_singular = any(
            word in words for word in singular_pronouns
        )

        has_plural = any(
            word in words for word in plural_pronouns
        )

        if has_plural and len(active_references) > 1:
            return {
                "status": "ambiguous",
                "reference": None,
                "candidates": list(active_references)
            }

        if has_singular:

            if len(active_references) == 1:
                reference = active_references[0]
                self.last_reference = reference

                return {
                    "status": "resolved",
                    "reference": reference,
                    "candidates": [reference]
                }

            if (
                self.last_reference
                and (
                    not active_references
                    or self.last_reference in active_references
                )
            ):
                return {
                    "status": "resolved",
                    "reference": self.last_reference,
                    "candidates": [self.last_reference]
                }

            if len(active_references) > 1:
                return {
                    "status": "ambiguous",
                    "reference": None,
                    "candidates": list(active_references)
                }
        if has_plural and len(active_references) == 1:
            reference = active_references[0]
            self.last_reference = reference

            return {
                "status": "resolved",
                "reference": reference,
                "candidates": [reference]
            }

        return {
            "status": "unresolved",
            "reference": None,
            "candidates": []
        }

    def detect(self, text):
        found = self.extract(text)
        components = self.get_component_references(found)

        if components:
            self.last_reference = components[0]
            return components[0]

        result = self.analyze(text)

        if result["status"] == "resolved":
            return result["reference"]

        return None

    def clear(self):
        self.last_reference = None
