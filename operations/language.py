"""Small language helpers for responses that do not need the AI model."""

import re


MARATHI_MARKERS = (
    "आहे", "आहेत", "माझा", "माझी", "माझे", "मला", "तुमचा", "तुम्ही",
    "कृपया", "वेळ", "वाजले", "मदत", "काय करू", "नमस्कार",
)
DEVANAGARI_PATTERN = re.compile(r"[\u0900-\u097F]")


def response_language(question: str) -> str:
    """Return the template language for Hindi, Marathi, or English commands."""
    normalized = question.casefold()
    if not DEVANAGARI_PATTERN.search(question):
        return "english"
    if any(marker in normalized for marker in MARATHI_MARKERS):
        return "marathi"
    return "hindi"
