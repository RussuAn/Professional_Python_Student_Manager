"""SQLAlchemy persistence entities for groups and students."""

from __future__ import annotations

from sqlalchemy import CheckConstraint, Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, validates

from student_manager.domain.value_objects import (
    Grade,
    normalize_group_name,
    normalize_person_name,
)


class Base(DeclarativeBase):
    pass


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    students: Mapped[list[Student]] = relationship(back_populates="group")

    @validates("name")
    def validate_name(self, _key: str, value: str) -> str:
        return normalize_group_name(value)


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint(
            "average_grade >= 0 AND average_grade <= 100",
            name="valid_grade",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    average_grade: Mapped[float] = mapped_column(Float, nullable=False)
    group_id: Mapped[int] = mapped_column(
        ForeignKey("groups.id", ondelete="RESTRICT"), nullable=False
    )
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    group: Mapped[Group] = relationship(back_populates="students")

    @validates("first_name")
    def validate_first_name(self, _key: str, value: str) -> str:
        return normalize_person_name(value, "Ім'я")

    @validates("last_name")
    def validate_last_name(self, _key: str, value: str) -> str:
        return normalize_person_name(value, "Прізвище")

    @validates("average_grade")
    def validate_grade(self, _key: str, value: float) -> float:
        return Grade(value).value

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name}"
