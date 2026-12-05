"""Short deterministic greetings."""

from operations.base import Operation, OperationResponse
from operations.language import response_language


class GreetingOperation(Operation):
    greeting_terms = {"hi", "hello", "hey", "namaste", "namaskar", "hola"}

    def can_handle(self, question: str) -> bool:
        words = question.lower().strip("!?., ").split()
        return bool(words) and len(words) <= 3 and any(word in self.greeting_terms for word in words)

    def execute(self, question: str) -> OperationResponse:
        language = response_language(question)
        if language == "english":
            answer = "Hello! I am JARVIS. You can ask me about the time, date, live weather or news, or any question."
        elif language == "marathi":
            answer = "नमस्कार! मी JARVIS आहे. तुम्ही वेळ, तारीख, लाईव्ह हवामान किंवा बातम्या विचारू शकता, किंवा कोणताही प्रश्न विचारू शकता."
        else:
            answer = "नमस्ते! मैं JARVIS हूँ। आप समय, तारीख, लाइव मौसम/खबरें या कोई भी सवाल पूछ सकते हैं।"
        return OperationResponse(
            answer=answer
        )
