from __future__ import annotations

from urllib.parse import quote_plus

import httpx

from config.settings import settings


class YouTubeService:
    async def search_educational_videos(self, query: str, limit: int = 3) -> list[str]:
        if not settings.youtube_api_key:
            # Fallback to direct search links when no API key is configured.
            return [
                f"https://www.youtube.com/results?search_query={quote_plus(query + ' lecture')}",
                f"https://www.youtube.com/results?search_query={quote_plus(query + ' tutorial')}",
            ][:limit]

        endpoint = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "snippet",
            "q": f"{query} educational",
            "maxResults": limit,
            "type": "video",
            "key": settings.youtube_api_key,
        }

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.get(endpoint, params=params)
                response.raise_for_status()
                items = response.json().get("items", [])
                return [
                    f"https://www.youtube.com/watch?v={item['id']['videoId']}"
                    for item in items
                    if item.get("id", {}).get("videoId")
                ]
        except Exception:
            return []
