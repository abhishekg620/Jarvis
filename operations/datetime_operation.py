"""Responses for current date and time commands."""

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from operations.base import Operation, OperationResponse


class DateTimeOperation(Operation):
    time_terms = ("time", "samay", "waqt", "kitne baje", "clock")
    date_terms = ("date", "today", "aaj", "tareekh", "din", "day")

    def __init__(self, timezone_name: str):
        try:
            self.timezone = ZoneInfo(timezone_name)
        except ZoneInfoNotFoundError:
            self.timezone = ZoneInfo("UTC")

    def can_handle(self, question: str) -> bool:
        normalized = question.lower()
        return any(term in normalized for term in self.time_terms + self.date_terms)

    def execute(self, question: str) -> OperationResponse:
        normalized = question.lower()
        now = datetime.now(self.timezone)
        wants_time = any(term in normalized for term in self.time_terms)
        wants_date = any(term in normalized for term in self.date_terms)

        if wants_time and wants_date:
            answer = now.strftime("Aaj %A, %d %B %Y hai aur abhi %I:%M %p baj rahe hain.")
        elif wants_date:
            answer = now.strftime("Aaj %A, %d %B %Y hai.")
        else:
            answer = now.strftime("Abhi %I:%M %p baj rahe hain.")

        return OperationResponse(answer=answer, realtime=True)
