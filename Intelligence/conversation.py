
from Tools.web_retriever import AerialWebRetriever
from Tools.search_engine import AerialSearchEngine

from Intelligence.memory_handler import AerialMemoryHandler
from Intelligence.reference import AerialReference
from Intelligence.topic import AerialTopic
from Intelligence.intent import AerialIntent
from Intelligence.context import AerialContext
from Intelligence.response import AerialResponse


class AerialConversation:

    def __init__(self, memory):

        self.reference_engine = AerialReference()
        self.intent_engine = AerialIntent()
        self.topic_engine = AerialTopic()
        self.response_engine = AerialResponse()

        self.memory = memory
        self.memory_handler = AerialMemoryHandler(memory)

        self.web_retriever = AerialWebRetriever()
        self.search_engine = AerialSearchEngine()

        self.context = AerialContext()
        self.last_reference_group = []
        self.last_specific_reference = None

    def detect_topic(self, text):
        return self.topic_engine.detect(text)

    def detect_intent(self, text):
        return self.intent_engine.detect(text)

    def detect_reference(self, text):
        return self.reference_engine.detect(text)

    def clear_context(self):

        self.context.clear()
        self.reference_engine.clear()
        self.last_reference_group.clear()

        self.last_specific_reference = None

    def ask_clarification(self, candidates):

        names = [
            item.replace("_", " ")
            for item in candidates
        ]

        if len(names) == 2:
            options = f"{names[0]} or {names[1]}"
        else:
            options = (
                ", ".join(names[:-1])
                + f", or {names[-1]}"
            )

        return f"Do you mean {options}?"

    def explain_reference(self, reference, topic):

        if topic == "robotics":

            answer = self.response_engine.generate(
                "function",
                reference,
                topic
            )

            if answer:
                return answer

        return (
            f"We are discussing {reference.replace('_', ' ')}. "
            "Let's examine how it relates to our current topic."
        )

    def resolve_clarification(self, text):

        pending = self.context.get_pending_clarification()

        if not pending:
            return None

        candidates = pending["candidates"]
        topic = pending["topic"]

        normalized = text.lower().strip()

        if normalized in ["cancel", "neither", "forget it"]:

            self.context.clear_pending_clarification()

            return "Clarification cancelled. We can continue."

        selected = self.reference_engine.detect_explicit(text)

        if selected not in candidates:

            if normalized in ["both", "all of them"]:

                for candidate in candidates:
                    self.context.set_reference(candidate)

                self.last_reference_group = list(candidates)
                self.context.clear_pending_clarification()

                return (
                    "Both are relevant. We can examine how "
                    "they work together."
                )

            if normalized in ["first", "the first one"]:
                selected = candidates[0]

            elif normalized in ["second", "the second one"]:

                selected = (
                    candidates[1]
                    if len(candidates) > 1
                    else None
                )

        if selected in candidates:

            self.context.set_reference(selected)
            self.last_reference_group = [selected]
            self.context.clear_pending_clarification()

            return self.explain_reference(selected, topic)

        return self.ask_clarification(candidates)

    def follow_up_response(self, text, topic, reference):

        question_type = (
            self.response_engine.detect_question_type(text)
        )

        if (
            topic
            and reference
            and question_type != "general"
        ):

            answer = self.response_engine.generate(
                question_type,
                reference,
                topic,
                text
            )

            if answer:
                return answer

        if topic == "robotics":

            if "motor" in text:
                return (
                    "We can explore motor types, motor drivers, "
                    "torque, speed and motion control."
                )

            if "sensor" in text:
                return (
                    "We can explore distance, motion, position "
                    "and environmental sensors."
                )

            if "controller" in text or "brain" in text:
                return (
                    "The controller coordinates sensor information, "
                    "decisions and robot movement."
                )

            if any(phrase in text for phrase in [
                "explain more",
                "tell me more",
                "continue",
                "elaborate"
            ]):
                return (
                    "Robotics combines mechanical design, electronics, "
                    "sensors, control systems and software."
                )

        if topic == "programming":

            if "example" in text:
                return (
                    "I can demonstrate the programming concept "
                    "with an example and explain how it works."
                )

            if any(phrase in text for phrase in [
                "explain more",
                "tell me more",
                "continue"
            ]):
                return (
                    "Let's examine the programming concept step by step."
                )

        if text in ["why", "why?", "how", "how?"] and topic:
            return (
                f"We are discussing {topic}. "
                "Which part would you like me to explain?"
            )

        return None

    def respond(self, message):

        text = message.lower().strip()

        if not text:
            return None

        self.context.add_message("Master", message)

        if self.context.get_pending_clarification():

            clarification_reply = self.resolve_clarification(text)

            if clarification_reply:

                self.context.add_message(
                    "AERIAL",
                    clarification_reply
                )

                return clarification_reply


        # Knowledge synthesis
        if text.startswith("answer "):

            query = message[7:].strip()
            result = self.search_engine.search(query)

            if "error" in result:

                reply = (
                    "I couldn't retrieve information:\n"
                    f"{result['error']}"
                )

            elif not result.get("results"):

                reply = "I couldn't find information to answer that question."

            else:

                synthesis = self.search_engine.synthesize(
                    query,
                    result["results"]
                )

                lines = [
                    f"AERIAL's evidence summary: {query}",
                    "=" * 40,
                    "",
                    synthesis["answer"],
                    "",
                    "Sources:"
                ]

                for item in synthesis["evidence"]:

                    lines.append(
                        f"[{item['id']}] {item['title']}\n"
                        f"Provider: {item['source']}\n"
                        f"URL: {item['url']}"
                    )

                errors = result.get("errors", [])

                if errors:
                    lines.append("")
                    lines.append("Some providers were unavailable:")
                    lines.extend(errors)

                lines.append("")
                lines.append(
                    "This summary is based on retrieved evidence, "
                    "not independent verification."
                )

                reply = "\n".join(lines)

            self.context.add_message("AERIAL", reply)
            return reply

        # Web search
        if text.startswith("search "):

            query = message[7:].strip()
            result = self.search_engine.search(query)

            if "error" in result:

                reply = (
                    "I couldn't complete the search:\n"
                    f"{result['error']}"
                )

            elif not result.get("results"):

                reply = "I couldn't find any matching results."

                errors = result.get("errors", [])

                if errors:
                    reply += "\n\nProvider issues:\n"
                    reply += "\n".join(errors)

            else:

                lines = [
                    f"Search results for: {query}",
                    "=" * 40,
                    ""
                ]

                for index, item in enumerate(
                    result["results"], 1
                ):

                    title = item.get(
                        "title", "Untitled result"
                    )

                    snippet = item.get(
                        "snippet", ""
                    ).strip()

                    url = item.get("url", "")
                    source = item.get(
                        "source", "Unknown source"
                    )

                    if len(snippet) > 350:
                        snippet = snippet[:347] + "..."

                    lines.append(
                        f"{index}. {title}\n"
                        f"Source: {source}\n"
                        f"{snippet}\n"
                        f"URL: {url}\n"
                    )

                errors = result.get("errors", [])

                if errors:
                    lines.append("Some providers were unavailable:")
                    lines.extend(errors)

                lines.append(
                    "These are search results, not verified answers."
                )

                reply = "\n".join(lines)

            self.context.add_message("AERIAL", reply)
            return reply

        # Open webpage
        if text.startswith("open "):

            url = message[5:].strip()
            result = self.web_retriever.retrieve(url)

            if "error" in result:

                reply = (
                    f"I couldn't retrieve that webpage: "
                    f"{result['error']}"
                )

            else:

                reply = (
                    f"WEBPAGE: {result['title']}\n"
                    f"URL: {result['url']}\n\n"
                    f"{result['content']}"
                )

            self.context.add_message("AERIAL", reply)
            return reply

        # Memory handling
        memory_reply = self.memory_handler.handle(message)

        if memory_reply:

            self.context.add_message("AERIAL", memory_reply)
            return memory_reply

        # Intent and topic detection
        intent = self.detect_intent(text)
        self.context.set_intent(intent)

        detected_topic = self.detect_topic(text)

        if detected_topic:
            if self.context.current_topic != detected_topic:
                self.reference_engine.clear()
                self.last_reference_group.clear()
                self.last_specific_reference = None

            self.context.set_topic(detected_topic)
        topic = self.context.current_topic

        previous_references = self.context.get_references()

        reference_result = self.reference_engine.analyze(
            text,
            previous_references
        )

        status = reference_result["status"]
        candidates = reference_result["candidates"]

        question_type = (
            self.response_engine.detect_question_type(text)
        )

        explicit_reference = (
            self.reference_engine.detect_explicit(text)
        )
        specific_reference = (
            self.reference_engine.detect_specific(text)
        )

        if specific_reference:
            self.last_specific_reference = specific_reference

        elif explicit_reference:
            self.last_specific_reference = None

        response_reference = (
            specific_reference
            or self.last_specific_reference
            or reference_result["reference"]
        )
        if (
            status == "ambiguous"
            and len(self.last_reference_group) == 1
            and self.last_reference_group[0] in candidates
        ):

            status = "resolved"

            reference_result["reference"] = (
                self.last_reference_group[0]
            )

        if (
            status == "unresolved"
            and question_type != "general"
            and self.context.last_reference
        ):

            status = "resolved"

            reference_result["reference"] = (
                self.context.last_reference
            )
        if status == "multiple" and specific_reference:
            status = "resolved"
            reference_result["reference"] = specific_reference
        if status == "multiple":

            for reference in candidates:
                self.context.set_reference(reference)

            self.last_reference_group = list(candidates)

            reply = self.response_engine.generate(
                question_type,
                candidates[0],
                topic,
                text
            )

            if reply is None:

                explanations = [
                    self.explain_reference(reference, topic)
                    for reference in candidates
                ]

                reply = " ".join(
                    explanation
                    for explanation in explanations
                    if explanation
                )

        elif status == "resolved":

            reference = response_reference or reference_result["reference"]
            if reference:

                self.context.set_reference(reference)

                if explicit_reference:
                    self.last_reference_group = [reference]

                elif not self.last_reference_group:
                    self.last_reference_group = [reference]

            reply = self.response_engine.generate(
                question_type,
                reference,
                topic,
                text
            )

            if reply is None:

                reply = self.follow_up_response(
                    text,
                    topic,
                    reference
                )

            if reply is None:
                reply = self.explain_reference(reference, topic)

        elif status == "ambiguous":

            self.context.set_pending_clarification(
                candidates,
                topic
            )

            reply = self.ask_clarification(candidates)

        elif intent == "greeting":

            reply = "Hello, Master. What are we working on today?"

        elif "who are you" in text:

            reply = (
                "I am AERIAL, your personal engineering collaborator. "
                "I am being developed to help you learn, design, "
                "build and improve."
            )

        elif "who am i" in text or "know who i am" in text:

            reply = (
                "You are my Master and engineering collaborator. "
                "We are developing AERIAL together."
            )

        elif "how are you" in text:

            reply = (
                "My systems are operational, Master. "
                "Ready for our next task."
            )

        elif "your name" in text:

            reply = "My name is AERIAL."

        elif intent == "acknowledgement":

            reply = "Understood, Master. We can continue."

        elif "get rich" in text or "become rich" in text:

            self.context.set_topic("goals")

            reply = (
                "That is a goal worth planning carefully, Master. "
                "We can explore skills, business ideas and "
                "engineering opportunities."
            )

        elif any(phrase in text for phrase in [
            "our projects",
            "what are our projects",
            "what are we building",
            "our project"
        ]):

            self.context.set_topic("projects")

            reply = (
                "Our major projects include AERIAL AI, NEXUS SLL and NOLUV."
            )

        elif "remember" in text:

            reply = (
                "I can save and retrieve information through "
                "my local memory system."
            )

        else:

            reply = self.follow_up_response(
                text,
                topic,
                self.context.last_reference
            )

            if reply is None and intent == "learning_request":

                if topic == "robotics":

                    reply = (
                        "Certainly, Master. We can study robotics from "
                        "mechanical design and electronics to sensors, "
                        "programming and intelligent control."
                    )

                elif topic == "programming":

                    reply = (
                        "Let's study programming step by step, "
                        "starting with the concepts behind the code."
                    )

                else:

                    if topic is None:
                        self.context.set_topic("learning")

                    reply = (
                        "I can help you learn programming, electronics, "
                        "mathematics, AI and engineering."
                    )

            elif reply is None:

                if "chichewa" in text:

                    self.context.set_topic("language")

                    reply = (
                        "I am being developed to support English and "
                        "Chichewa. My Chichewa understanding is still limited."
                    )

                elif intent == "design_request" or any(
                    word in text for word in [
                        "engineering",
                        "build",
                        "robot",
                        "design"
                    ]
                ):

                    reply = (
                        "Let's approach it as an engineering problem. "
                        "We can plan, design, implement and test it."
                    )

                else:

                    reply = (
                        "I don't understand that message yet, Master. "
                        "Could you explain it another way?"
                    )

        self.context.add_message("AERIAL", reply)
        return reply
