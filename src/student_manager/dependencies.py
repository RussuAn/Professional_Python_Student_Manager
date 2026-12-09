"""FastAPI dependency providers for database sessions."""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy.orm import Session

from student_manager.config import get_settings
from student_manager.database import engine_from_url, make_session_factory

_engine = engine_from_url(get_settings().database_url)
SessionLocal = make_session_factory(_engine)


def get_session() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session
