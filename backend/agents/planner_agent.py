from __future__ import annotations

from agents.base_agent import BaseAgent
from services.llm_service import LLMService


class LearningPlannerAgent(BaseAgent):
    def __init__(self, llm_service: LLMService) -> None:
        super().__init__(name="learning_planner")
        self.llm_service = llm_service

    async def run(self, topic: str, level: str, goal: str) -> list[str]:
        default_modules = [
            "Introduction",
            "Core Intuition",
            "Mathematical Formulation",
            "Algorithm Walkthrough",
            "Implementation",
            "Real-world Applications",
            "Practice and Review",
        ]

        system_prompt = (
            "You are a curriculum planner for technical education. "
            "Return strict JSON: {\"modules\": [string, ...]}."
        )
        user_prompt = (
            f"Topic: {topic}\n"
            f"Level: {level}\n"
            f"Goal: {goal}\n"
            "Generate 6-8 ordered modules from fundamentals to applied mastery."
        )
        result = await self.llm_service.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            default_payload={"modules": default_modules},
        )
        modules = result.get("modules", default_modules)
        return [str(m).strip() for m in modules if str(m).strip()]
