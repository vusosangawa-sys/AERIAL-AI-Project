
import re

from Knowledge.robotics import RoboticsKnowledge


class AerialResponse:

    def __init__(self):
        self.robotics_knowledge = RoboticsKnowledge()

        self.question_types = {
            "function": [
                "what does it do", "what do they do",
                "what do sensors do", "what do motors do",
                "what do actuators do", "what do controllers do",
                "what do robots do", "what does a sensor do",
                "what does the sensor do", "what does a motor do",
                "what does the motor do",
                "what does the controller do",
                "what does a microcontroller do",
                "what is its function", "what are its functions",
                "what is the role"
            ],
            "purpose": [
                "why is it important", "why are they important",
                "why is it needed", "why are they needed",
                "why do we need it", "why do we need them",
                "what is its purpose", "what are they needed for"
            ],
            "process": [
                "how does it work", "how do they work",
                "how does it operate", "how do they operate",
                "how does it function", "how is it used",
                "how does it do"
            ],
            "classification": [
                "what types", "which types", "what kinds",
                "what types exist", "what types are there",
                "what kinds exist", "types of"
            ],
            "example": [
                "give me an example", "give me example",
                "give an example", "show me an example",
                "show me example", "for example", "example"
            ],
            "comparison": [
                "what is the difference", "what are the differences",
                "difference between", "compare"
            ],
            "disadvantages": [
                "what are its disadvantages",
                "what are their disadvantages",
                "what are the disadvantages",
                "what are the drawbacks",
                "disadvantages",
                "drawbacks"
                 ],

            "advantages": [
                "what are its advantages",
                "what are their advantages",
                "what are the advantages",
                "what are the benefits",
                "what are its benefits",
                "advantages",
                "benefits"
            ],
            "limitations": [
                "what are its limitations",
                "what are their limitations",
                "what are the limitations",
                "what can't it do",
                "limitations",
                "weaknesses"
            ],
            "applications": [
                "where is it used",
                "where are they used",
                "where are these used",
                "what are its applications",
                "what are their applications",
                "what are the applications",
                "what is it used for",
                "what are they used for",
                "applications",
                "use cases"
            ],


            "accuracy": [
                "how accurate is it",
                "how accurate are they",
                "what is its accuracy",
                "what is their accuracy",
                "how precise is it",
                "how precise are they",
                "accuracy",
                "precision"
            ],

            "follow_up": [
                "explain more", "tell me more", "continue", "elaborate"
            ]
        }



    def normalize_question(self, text):
        text = re.sub(r"[^\w\s]", "", text.lower().strip())
        text = re.sub(r"\s+", " ", text)

        corrections = {
            "importent": "important",
            "improtant": "important",
            "exampel": "example",
            "exampl": "example",
            "doe": "does"
        }

        return " ".join(
            corrections.get(word, word)
            for word in text.split()
        )

    def detect_question_type(self, text):
        text = self.normalize_question(text)

        for question_type, phrases in self.question_types.items():
            if any(phrase in text for phrase in phrases):
                return question_type

        if re.search(r"\\bexplain\\b", text):
            return "process"

        if re.search(r"\\bhow\\s+do(?:es)?\\b.*\\bwork\\b", text):
            return "process"

        if re.search(
            r"\\bwhat\\s+(?:do|does)\\s+"
            r"(?:(?:the|a|an)\\s+)?"
            r"(?:sensors?|motors?|actuators?|controllers?|"
            r"robots?|microcontrollers?|encoders?)\\s+do\\b",
            text
        ):
            return "function"

        if re.search(r"\\bwhy\\b", text):
            return "purpose"

        return "general"

    def compare_items(self, text):
        text = self.normalize_question(text)

        comparison_items = {
            "ultrasonic_sensor": {
                "definition": "Uses sound waves to measure distance.",
                "method": "Sends sound pulses and measures their return time.",
                "strength": "Can measure distance without relying on visible light.",
                "limitation": "Soft surfaces and object angles can affect readings."
            },
            "infrared_sensor": {
                "definition": "Uses infrared radiation to detect objects or measure distance.",
                "method": "Detects infrared energy or reflected infrared light.",
                "strength": "Can detect nearby objects quickly.",
                "limitation": "Sunlight and target reflectivity can affect readings."
            },
            "distance_sensor": {
                "definition": "Detects the distance between a sensor and an object.",
                "method": "Uses technologies such as ultrasonic or infrared measurement.",
                "strength": "Provides distance information for navigation and obstacle detection.",
                "limitation": "Accuracy depends on the sensing technology and environment."
            },
            "motion_sensor": {
                "definition": "Detects movement or changes in an object's position.",
                "method": "Uses technologies such as infrared or microwave detection.",
                "strength": "Helps robots detect movement in their surroundings.",
                "limitation": "Detection range and accuracy depend on sensor type and conditions."
            },
            "dc_motor": {
                "definition": "Converts electrical energy into continuous rotational movement.",
                "method": "Uses electrical current and magnetic forces to produce rotation.",
                "strength": "Provides continuous rotation and straightforward speed control.",
                "limitation": "Does not inherently provide position feedback."
            },
            "servo_motor": {
                "definition": "Provides controlled movement using a feedback system.",
                "method": "Uses feedback and a controller to regulate movement.",
                "strength": "Provides controlled positioning.",
                "limitation": "Movement is limited by its design and specifications."
            },
            "stepper_motor": {
                "definition": "Moves in controlled angular steps.",
                "method": "Uses electrical pulses to move through defined steps.",
                "strength": "Allows step-based positioning without necessarily requiring feedback.",
                "limitation": "Can lose position if overloaded or steps are missed."
            },
            "microcontroller": {
                "definition": "Processes inputs and controls electronic devices.",
                "method": "Executes programmed instructions using its processor and peripherals.",
                "strength": "Combines processing, memory and input/output functions in one chip.",
                "limitation": "Has limited processing power and memory compared with general-purpose computers."
            }
        }

        aliases = {
            "ultrasonic_sensor": ["ultrasonic sensor", "ultrasonic sensors"],
            "infrared_sensor": ["infrared sensor", "infrared sensors"],
            "distance_sensor": ["distance sensor", "distance sensors", "distance"],
            "motion_sensor": ["motion sensor", "motion sensors"],
            "dc_motor": ["dc motor", "dc motors"],
            "servo_motor": ["servo motor", "servo motors"],
            "stepper_motor": ["stepper motor", "stepper motors"],
            "microcontroller": ["microcontroller", "microcontrollers"]
        }

        found = []

        for item, names in aliases.items():
            for name in names:
                match = re.search(r"\b" + re.escape(name) + r"\b", text)

                if match:
                    found.append((match.start(), item))
                    break

        found.sort()

        if len(found) < 2:
            return None

        first = found[0][1]
        second = found[1][1]

        answer = []

        for item in (first, second):
            details = comparison_items[item]
            answer.append(
                f"{item.replace('_', ' ').capitalize()}:\n"
                f"Definition: {details['definition']}\n"
                f"Method: {details['method']}\n"
                f"Strength: {details['strength']}\n"
                f"Limitation: {details['limitation']}"
            )

        return "\n\n".join(answer)

    def generate(self, question_type, reference, topic, question_text=""):

        if not reference:
            return None

        if question_type == "comparison":
            comparison = self.compare_items(question_text)
            if comparison:
                return comparison

        if topic == "robotics":

            answer = self.robotics_knowledge.get_answer(
                reference, question_type
            )

            if answer is None:
                answer = self.robotics_knowledge.get_extended_answer(
                    reference, question_type
                )

            return answer

        return None

