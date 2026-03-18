from fastapi import APIRouter

from core.pipeline import CourseGenerationPipeline
from models.course_schema import CourseGenerateRequest, CourseResponse

router = APIRouter(prefix="/api", tags=["course"])
pipeline = CourseGenerationPipeline()


@router.post("/generate-course", response_model=CourseResponse)
async def generate_course(payload: CourseGenerateRequest) -> CourseResponse:
    return await pipeline.generate_course(payload)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/courses/recent")
async def list_recent_courses(limit: int = 20) -> dict[str, list[dict[str, str]]]:
    return {"items": pipeline.list_recent_courses(limit=limit)}
