from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


DifficultyLevel = Literal["Beginner", "Intermediate", "Advanced"]
QuestionType = Literal["mcq", "short_answer", "coding"]


class CourseGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)
    level: DifficultyLevel = "Beginner"
    goal: str = Field(default="General Mastery", min_length=2, max_length=160)


class ResourceBundle(BaseModel):
    videos: list[str] = Field(default_factory=list)
    articles: list[str] = Field(default_factory=list)


class QuizQuestion(BaseModel):
    question_type: QuestionType
    question: str
    options: list[str] = Field(default_factory=list)
    answer: str
    explanation: str | None = None


class CourseSection(BaseModel):
    id: str
    title: str
    explanation: Any
    examples: list[Any] = Field(default_factory=list)
    code_snippets: list[Any] = Field(default_factory=list)
    practice_questions: list[Any] = Field(default_factory=list)
    resources: ResourceBundle = Field(default_factory=ResourceBundle)


class CourseGraphNode(BaseModel):
    id: str
    label: str


class CourseGraphEdge(BaseModel):
    source: str
    target: str


class CourseGraph(BaseModel):
    nodes: list[CourseGraphNode] = Field(default_factory=list)
    edges: list[CourseGraphEdge] = Field(default_factory=list)


class CourseResponse(BaseModel):
    title: str
    level: DifficultyLevel
    goal: str
    sections: list[CourseSection]
    quiz: list[QuizQuestion]
    knowledge_graph: CourseGraph | None = None
