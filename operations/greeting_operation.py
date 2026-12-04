"""Short deterministic greetings."""

from operations.base import Operation, OperationResponse


class GreetingOperation(Operation):
    greeting_terms = {"hi", "hello", "hey", "namaste", "namaskar", "hola"}

    def can_handle(self, question: str) -> bool:
        words = question.lower().strip("!?., ").split()
        return bool(words) and len(words) <= 3 and any(word in self.greeting_terms for word in words)

    def execute(self, question: str) -> OperationResponse:
        return OperationResponse(
            answer=(
                "Namaste! Main JARVIS hoon. Aap time, date, live weather/news, "
                "ya koi bhi sawaal pooch sakte hain."
            )
        )
