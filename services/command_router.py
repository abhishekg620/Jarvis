"""Routes a question to a dedicated operation when one matches."""

from typing import Optional

from operations.base import Operation, OperationResponse
from operations.datetime_operation import DateTimeOperation
from operations.greeting_operation import GreetingOperation
from operations.help_operation import HelpOperation


class CommandRouter:
    def __init__(self, timezone_name: str):
        self.operations: list[Operation] = [
            DateTimeOperation(timezone_name),
            GreetingOperation(),
            HelpOperation(),
        ]

    def route(self, question: str) -> Optional[OperationResponse]:
        for operation in self.operations:
            if operation.can_handle(question):
                return operation.execute(question)
        return None
