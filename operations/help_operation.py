"""Built-in command reference."""

from operations.base import Operation, OperationResponse


class HelpOperation(Operation):
    help_terms = ("help", "commands", "command", "kya kar sakte", "madad", "kya kya")

    def can_handle(self, question: str) -> bool:
        normalized = question.lower()
        return any(term in normalized for term in self.help_terms)

    def execute(self, question: str) -> OperationResponse:
        return OperationResponse(
            answer=(
                "Main current time/date, live weather/news, aur general AI questions handle kar sakta hoon. "
                "Aap bol sakte hain: 'Hey Jarvis, time kya hua hai?', "
                "'aaj ka weather batao', ya koi normal sawaal."
            )
        )
