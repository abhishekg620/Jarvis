"""Single orchestration layer for every JARVIS question."""

from config import Settings
from operations.base import OperationResponse
from services.ai_service import AiService
from services.command_router import CommandRouter
from services.search_service import LiveSearchService


class JarvisService:
    def __init__(self, settings: Settings):
        self.command_router = CommandRouter(settings.timezone)
        self.search_service = LiveSearchService(settings)
        self.ai_service = AiService(settings)

    def answer(
        self,
        question: str,
        armor_mission: bool = False,
        mission_history: list[dict[str, str]] | None = None,
    ) -> OperationResponse:
        if not armor_mission:
            operation_response = self.command_router.route(question)
            if operation_response:
                return operation_response

        live_context = None
        sources = []
        if self.search_service.requires_live_search(question):
            live_context, sources, search_error = self.search_service.search(question)
            if search_error:
                return OperationResponse(answer=search_error)

        answer = self.ai_service.ask(
            question,
            live_context,
            armor_mission=armor_mission,
            mission_history=mission_history,
        )
        return OperationResponse(
            answer=answer,
            realtime=bool(live_context),
            sources=sources,
        )
