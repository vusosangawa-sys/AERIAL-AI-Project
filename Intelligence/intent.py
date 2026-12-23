class AerialIntent:

    def detect(self, text):
        text = text.lower().strip()

        if text in ["hello", "hi", "hey", "hello aerial"]:
            return "greeting"

        if text in [
            "okay", "ok", "got it", "understood",
            "i understand", "i hear you"
        ]:
            return "acknowledgement"

        if any(phrase in text for phrase in [
            "explain more", "tell me more",
            "continue", "what about"
        ]):
            return "follow_up"

        if text.startswith((
            "what ", "how ", "why ", "when ",
            "where ", "who ", "which ", "wht "
        )):
            return "question"

        if any(phrase in text for phrase in [
            "teach me", "learn", "study", "explain"
        ]):
            return "learning_request"

        if any(word in text for word in [
            "build", "design", "create", "develop"
        ]):
            return "design_request"

        if any(phrase in text for phrase in [
            "help me", "show me", "guide me"
        ]):
            return "assistance_request"

        return "general_statement"
