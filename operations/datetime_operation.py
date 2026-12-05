"""Responses for current date and time commands."""

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from operations.base import Operation, OperationResponse
from operations.language import response_language


class DateTimeOperation(Operation):
    time_terms = ("time", "samay", "waqt", "kitne baje", "clock", "वेळ", "वाजले")
    date_terms = ("date", "today", "aaj", "tareekh", "din", "day", "तारीख", "आज")
    marathi_weekdays = ("सोमवार", "मंगळवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार")
    marathi_months = (
        "जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "मे", "जून",
        "जुलै", "ऑगस्ट", "सप्टेंबर", "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर",
    )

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
        language = response_language(question)

        if language == "english":
            if wants_time and wants_date:
                answer = now.strftime("Today is %A, %d %B %Y, and it is now %I:%M %p.")
            elif wants_date:
                answer = now.strftime("Today is %A, %d %B %Y.")
            else:
                answer = now.strftime("It is now %I:%M %p.")
        elif language == "marathi":
            date = (
                f"आज {self.marathi_weekdays[now.weekday()]}, {now.day} "
                f"{self.marathi_months[now.month - 1]} {now.year} आहे"
            )
            time = now.strftime("%I:%M %p")
            if wants_time and wants_date:
                answer = f"{date} आणि आता {time} वाजले आहेत."
            elif wants_date:
                answer = f"{date}."
            else:
                answer = f"आता {time} वाजले आहेत."
        else:
            if wants_time and wants_date:
                answer = now.strftime("आज %A, %d %B %Y है और अभी %I:%M %p बजे हैं।")
            elif wants_date:
                answer = now.strftime("आज %A, %d %B %Y है।")
            else:
                answer = now.strftime("अभी %I:%M %p बजे हैं।")

        return OperationResponse(answer=answer, realtime=True)
