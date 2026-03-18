from __future__ import annotations

from urllib.parse import quote_plus

import httpx


class SearchService:
    async def wikipedia_summary_link(self, topic: str) -> str:
        title = topic.strip().replace(" ", "_")
        endpoint = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(endpoint)
                if response.status_code == 200:
                    data = response.json()
                    if data.get("content_urls", {}).get("desktop", {}).get("page"):
                        return data["content_urls"]["desktop"]["page"]
        except Exception:
            pass

        return f"https://en.wikipedia.org/wiki/{title}"

    async def duckduckgo_links(self, query: str, limit: int = 3) -> list[str]:
        # Free no-key fallback via search URLs.
        return [
            f"https://duckduckgo.com/?q={quote_plus(query + ' tutorial')}",
            f"https://duckduckgo.com/?q={quote_plus(query + ' examples')}",
            f"https://duckduckgo.com/?q={quote_plus(query + ' explained')}",
        ][:limit]
