"""Tavily-backed live search for questions that require current information."""

from typing import Dict, List, Optional, Tuple

import requests

from config import Settings


class LiveSearchService:
    search_url = "https://api.tavily.com/search"
    realtime_terms = (
        "current", "today", "latest", "news", "weather", "temperature",
        "president", "prime minister", "price", "stock", "crypto", "score",
        "match", "live", "time", "date", "aaj", "abhi", "taaza", "mausam",
        "khabar", "rashtrapati", "pradhan mantri", "rate", "bhav", "kaun hai",
    )

    def __init__(self, settings: Settings):
        self.api_key = settings.tavily_api_key

    def requires_live_search(self, question: str) -> bool:
        normalized = question.lower()
        return any(term in normalized for term in self.realtime_terms)

    def search(
        self, question: str
    ) -> Tuple[Optional[str], List[Dict[str, str]], Optional[str]]:
        if not self.api_key:
            return None, [], "Real-time search needs a Tavily API key. Set TAVILY_API_KEY and restart JARVIS."

        try:
            response = requests.post(
                self.search_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "query": question,
                    "search_depth": "basic",
                    "topic": "general",
                    "max_results": 5,
                    "include_answer": False,
                },
                timeout=20,
            )
            response.raise_for_status()
            payload = response.json()
        except (requests.RequestException, ValueError) as error:
            return None, [], f"Live search could not complete: {error}"

        sources = []
        for result in payload.get("results", []):
            title = result.get("title", "Source")
            url = result.get("url", "")
            content = result.get("content", "").strip()
            if content and url:
                sources.append({"title": title, "url": url, "content": content})

        if not sources:
            return None, [], "No reliable live information was found for that question."

        context = "\n\n".join(
            f"Source: {source['title']}\nURL: {source['url']}\nDetails: {source['content']}"
            for source in sources
        )
        return context, sources, None
