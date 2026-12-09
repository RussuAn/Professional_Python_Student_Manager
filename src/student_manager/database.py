"""SQLAlchemy engine factories with SQLite foreign-key enforcement."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session, sessionmaker


def engine_from_url(url: str) -> Engine:
    parsed = make_url(url)
    if parsed.get_backend_name() == "sqlite" and parsed.database not in (None, "", ":memory:"):
        database_path = Path(parsed.database)
        database_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, echo=False, pool_pre_ping=True)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _record) -> None:
            connection.execute("PRAGMA foreign_keys=ON")

    return engine


def make_engine(path: Path) -> Engine:
    return engine_from_url(f"sqlite:///{path.as_posix()}")


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)
