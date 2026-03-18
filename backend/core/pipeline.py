from __future__ import annotations

from agents.assessment_agent import AssessmentAgent
from agents.content_agent import ContentGeneratorAgent
from agents.knowledge_graph_agent import KnowledgeGraphAgent
from agents.planner_agent import LearningPlannerAgent
from agents.resource_agent import ResourceFinderAgent
from config.settings import settings
from models.course_schema import (
    CourseGenerateRequest,
    CourseResponse,
    CourseSection,
    QuizQuestion,
    ResourceBundle,
)
from services.cache_service import InMemoryCache
from services.content_normalizer import ensure_list, normalize_content, normalize_module_name
from services.llm_service import LLMService
from services.rag_service import RAGService
from services.search_service import SearchService
from services.storage_service import CourseStorageService
from services.youtube_service import YouTubeService


class CourseGenerationPipeline:
    def __init__(self) -> None:
        llm_service = LLMService()
        self.cache = InMemoryCache()
        self.rag_service = RAGService()
        self.storage_service = CourseStorageService()

        self.storage_service.initialize()

        self.planner_agent = LearningPlannerAgent(llm_service=llm_service)
        self.resource_agent = ResourceFinderAgent(
            youtube_service=YouTubeService(),
            search_service=SearchService(),
        )
        self.content_agent = ContentGeneratorAgent(
            llm_service=llm_service,
            rag_service=self.rag_service,
        )
        self.assessment_agent = AssessmentAgent(llm_service=llm_service)
        self.graph_agent = KnowledgeGraphAgent()

    @staticmethod
    def _cache_key(payload: CourseGenerateRequest) -> str:
        return f"{payload.topic}|{payload.level}|{payload.goal}"

    async def generate_course(self, payload: CourseGenerateRequest) -> CourseResponse:
        cache_key = self._cache_key(payload)
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        stored = self.storage_service.get_by_cache_key(cache_key)
        if stored:
            self.cache.set(cache_key, stored, ttl_seconds=settings.cache_ttl_seconds)
            return stored

        modules = await self.planner_agent.run(
            topic=payload.topic,
            level=payload.level,
            goal=payload.goal,
        )

        await self.rag_service.ingest_documents(
            [
                {
                    "topic": payload.topic,
                    "section": "course-overview",
                    "title": "Course objective",
                    "source": "planner",
                    "content": (
                        f"Topic: {payload.topic}. Level: {payload.level}. Goal: {payload.goal}. "
                        f"Planned modules: {', '.join(modules)}"
                    ),
                }
            ]
        )

        sections: list[CourseSection] = []
        for index, module in enumerate(modules, start=1):
            clean_module_name = normalize_module_name(module)
            resources = await self.resource_agent.run(topic=payload.topic, module=module)

            # Ingest resource metadata/content hints before content generation.
            docs_to_ingest = [
                {
                    "topic": payload.topic,
                    "section": module,
                    "title": f"{payload.topic} - {module}",
                    "source": "resource_agent",
                    "content": (
                        f"Section {module} for {payload.topic}. "
                        f"Video resources: {', '.join(resources.get('videos', []))}. "
                        f"Article resources: {', '.join(resources.get('articles', []))}."
                    ),
                }
            ]
            await self.rag_service.ingest_documents(docs_to_ingest)

            content = await self.content_agent.run(
                topic=payload.topic,
                module=module,
                level=payload.level,
            )

            sections.append(
                CourseSection(
                    id=f"section-{index}",
                    title=f"Module {index}: {clean_module_name}",
                    explanation=normalize_content(content.get("explanation", "")),
                    examples=[
                        normalize_content(x)
                        for x in ensure_list(content.get("examples", []))
                    ],
                    code_snippets=[
                        normalize_content(x)
                        for x in ensure_list(content.get("code_snippets", []))
                    ],
                    practice_questions=[
                        normalize_content(x)
                        for x in ensure_list(content.get("practice_questions", []))
                    ],
                    resources=ResourceBundle(
                        videos=[str(x) for x in resources.get("videos", [])],
                        articles=[str(x) for x in resources.get("articles", [])],
                    ),
                )
            )

        quiz_raw = await self.assessment_agent.run(
            topic=payload.topic,
            modules=modules,
            level=payload.level,
        )
        quiz = [QuizQuestion(**q) for q in quiz_raw]
        graph = await self.graph_agent.run(topic=payload.topic, modules=modules)

        course = CourseResponse(
            title=payload.topic,
            level=payload.level,
            goal=payload.goal,
            sections=sections,
            quiz=quiz,
            knowledge_graph=graph,
        )

        self.storage_service.upsert(
            cache_key=cache_key,
            topic=payload.topic,
            level=payload.level,
            goal=payload.goal,
            payload=course,
        )
        self.cache.set(cache_key, course, ttl_seconds=settings.cache_ttl_seconds)
        return course

    def list_recent_courses(self, limit: int = 20) -> list[dict[str, str]]:
        return self.storage_service.list_recent(limit=limit)
