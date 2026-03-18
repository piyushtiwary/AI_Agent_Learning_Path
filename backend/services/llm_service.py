from __future__ import annotations

import json
from typing import Any

import httpx

from config.settings import settings


class LLMService:
    """Small provider adapter that can be swapped for HF Transformers or vLLM."""

    async def _generate_via_groq(
        self,
        system_prompt: str,
        user_prompt: str,
        default_payload: dict[str, Any],
    ) -> dict[str, Any]:
        if not settings.groq_api_key:
            return default_payload

        payload = {
            "model": settings.groq_model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        headers = {
            "Authorization": f"Bearer {settings.groq_api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.post(
                    f"{settings.groq_base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                raw = (
                    response.json()
                    .get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                )
                if not raw:
                    return default_payload
                return json.loads(raw)
        except Exception:
            return default_payload

    async def _generate_via_ollama(
        self,
        system_prompt: str,
        user_prompt: str,
        default_payload: dict[str, Any],
    ) -> dict[str, Any]:
        payload = {
            "model": settings.ollama_model,
            "stream": False,
            "format": "json",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/chat", json=payload
                )
                response.raise_for_status()
                raw = response.json().get("message", {}).get("content", "")
                if not raw:
                    return default_payload
                return json.loads(raw)
        except Exception:
            # Fallback keeps API useful even without provider running.
            return default_payload

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        default_payload: dict[str, Any],
    ) -> dict[str, Any]:
        provider = settings.llm_provider.strip().lower()
        if provider == "groq":
            return await self._generate_via_groq(system_prompt, user_prompt, default_payload)
        if provider == "ollama":
            return await self._generate_via_ollama(system_prompt, user_prompt, default_payload)
        return default_payload
