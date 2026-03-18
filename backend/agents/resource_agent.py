from __future__ import annotations

from agents.base_agent import BaseAgent
from services.search_service import SearchService
from services.youtube_service import YouTubeService


class ResourceFinderAgent(BaseAgent):
    def __init__(
        self, youtube_service: YouTubeService, search_service: SearchService
    ) -> None:
        super().__init__(name="resource_finder")
        self.youtube_service = youtube_service
        self.search_service = search_service

    async def run(self, topic: str, module: str) -> dict[str, list[str]]:
        query = f"{topic} {module}"
        videos = await self.youtube_service.search_educational_videos(query=query, limit=3)
        wiki = await self.search_service.wikipedia_summary_link(topic=query)
        links = await self.search_service.duckduckgo_links(query=query, limit=2)

        return {
            "videos": videos,
            "articles": [wiki, *links],
        }
