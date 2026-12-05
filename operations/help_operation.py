"""Built-in command reference."""

from operations.base import Operation, OperationResponse
from operations.language import response_language


class HelpOperation(Operation):
    help_terms = (
        "help", "commands", "command", "kya kar sakte", "madad", "kya kya",
        "मदत", "काय करू शकता",
    )

    def can_handle(self, question: str) -> bool:
        normalized = question.lower()
        return any(term in normalized for term in self.help_terms)

    def execute(self, question: str) -> OperationResponse:
        language = response_language(question)
        if language == "english":
            answer = (
                "I can handle the current time and date, live weather and news, and general AI questions. "
                "Try: 'What time is it?', 'What's today's weather?', or any normal question."
            )
        elif language == "marathi":
            answer = (
                "मी सध्याची वेळ आणि तारीख, लाईव्ह हवामान व बातम्या आणि सामान्य AI प्रश्न हाताळू शकतो. "
                "उदाहरणार्थ: 'किती वाजले?', 'आजचे हवामान कसे आहे?', किंवा कोणताही प्रश्न विचारा."
            )
        else:
            answer = (
                "मैं वर्तमान समय/तारीख, लाइव मौसम/खबरें और सामान्य AI सवाल संभाल सकता हूँ। "
                "आप पूछ सकते हैं: 'अभी कितने बजे हैं?', 'आज मौसम कैसा है?', या कोई भी सामान्य सवाल।"
            )
        return OperationResponse(
            answer=answer
        )
