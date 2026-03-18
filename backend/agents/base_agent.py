from __future__ import annotations

from abc import ABC, abstractmethod


class BaseAgent(ABC):
    name: str

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    async def run(self, *args, **kwargs):
        """Execute the agent task and return structured output."""
