from __future__ import annotations

from agents.base_agent import BaseAgent
from services.llm_service import LLMService


class AssessmentAgent(BaseAgent):
    def __init__(self, llm_service: LLMService) -> None:
        super().__init__(name="assessment")
        self.llm_service = llm_service

    async def run(self, topic: str, modules: list[str], level: str) -> list[dict]:
        default_payload = {
            "questions": [
                {
                    "question_type": "mcq",
                    "question": "What does the learning rate control?",
                    "options": [
                        "Dataset size",
                        "Step size during optimization",
                        "Number of model layers",
                        "Batch normalization",
                    ],
                    "answer": "Step size during optimization",
                    "explanation": "The learning rate determines how large each parameter update is.",
                },
                {
                    "question_type": "short_answer",
                    "question": f"Why is {topic} important in modern ML pipelines?",
                    "options": [],
                    "answer": "It helps iteratively minimize loss and learn model parameters.",
                    "explanation": "Optimization quality drives model performance.",
                },
                {
                    "question_type": "coding",
                    "question": "Write pseudocode for one training iteration.",
                    "options": [],
                    "answer": "Forward pass, compute loss, backprop gradients, update parameters.",
                    "explanation": "This is the standard training loop for differentiable models.",
                },
            ]
        }

        system_prompt = (
            "You are a quiz generator. Return strict JSON: {\"questions\": [..]} with "
            "question_type in [mcq, short_answer, coding]."
        )
        user_prompt = (
            f"Topic: {topic}\nLevel: {level}\nModules: {modules}\n"
            "Create 6 balanced quiz questions (MCQ, short answer, coding)."
        )
        result = await self.llm_service.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            default_payload=default_payload,
        )
        return result.get("questions", default_payload["questions"])
