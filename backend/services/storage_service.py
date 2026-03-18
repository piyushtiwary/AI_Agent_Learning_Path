from __future__ import annotations

import json

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from config.settings import settings
from db.base import Base
from db.models import StoredCourse
from models.course_schema import CourseResponse


class CourseStorageService:
    def __init__(self) -> None:
        connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
        self.engine = create_engine(settings.database_url, future=True, connect_args=connect_args)
        self.session_factory = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)

    def initialize(self) -> None:
        Base.metadata.create_all(bind=self.engine)

    def get_by_cache_key(self, cache_key: str) -> CourseResponse | None:
        with Session(self.engine) as session:
            statement = select(StoredCourse).where(StoredCourse.cache_key == cache_key)
            course = session.execute(statement).scalar_one_or_none()
            if not course:
                return None
            return CourseResponse.model_validate(json.loads(course.payload_json))

    def upsert(self, cache_key: str, topic: str, level: str, goal: str, payload: CourseResponse) -> None:
        serialized = payload.model_dump_json()
        with Session(self.engine) as session:
            statement = select(StoredCourse).where(StoredCourse.cache_key == cache_key)
            existing = session.execute(statement).scalar_one_or_none()

            if existing:
                existing.payload_json = serialized
                existing.topic = topic
                existing.level = level
                existing.goal = goal
            else:
                session.add(
                    StoredCourse(
                        cache_key=cache_key,
                        topic=topic,
                        level=level,
                        goal=goal,
                        payload_json=serialized,
                    )
                )
            session.commit()

    def list_recent(self, limit: int = 20) -> list[dict[str, str]]:
        with Session(self.engine) as session:
            statement = select(StoredCourse).order_by(StoredCourse.updated_at.desc()).limit(limit)
            rows = session.execute(statement).scalars().all()
            return [
                {
                    "topic": row.topic,
                    "level": row.level,
                    "goal": row.goal,
                    "cache_key": row.cache_key,
                    "updated_at": row.updated_at.isoformat() if row.updated_at else "",
                }
                for row in rows
            ]
