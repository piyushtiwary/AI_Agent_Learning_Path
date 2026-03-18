from __future__ import annotations

from agents.base_agent import BaseAgent
from services.llm_service import LLMService
from services.rag_service import RAGService


class ContentGeneratorAgent(BaseAgent):
    def __init__(self, llm_service: LLMService, rag_service: RAGService) -> None:
        super().__init__(name="content_generator")
        self.llm_service = llm_service
        self.rag_service = rag_service

    async def run(self, topic: str, module: str, level: str) -> dict:
        retrieved_context = await self.rag_service.retrieve_context(topic=topic, section=module)

        default_payload = {
            "explanation": f"{module} introduces key ideas of {topic} for {level} learners.",
            "examples": [
                f"Example 1: Intuitive view of {module} in {topic}.",
                f"Example 2: Practical use of {module}.",
            ],
            "code_snippets": [
                "# Python example\nlearning_rate = 0.01\nfor epoch in range(10):\n    pass"
            ],
            "practice_questions": [
                f"How would you explain {module} to a peer?",
                f"Where is {module} used in real systems?",
            ],
        }

        system_prompt = (
            "You are a technical educator. Return strict JSON with keys: "
            "explanation, examples, code_snippets, practice_questions."
        )
        user_prompt = (
            f"Topic: {topic}\nModule: {module}\nLevel: {level}\n"
            f"Context: {retrieved_context}\n"
            "Generate concise, accurate teaching content."
        )
        return await self.llm_service.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            default_payload=default_payload,
        )
