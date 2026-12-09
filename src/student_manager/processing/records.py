"""Canonical immutable data-transfer record shared by CSV, analytics and benchmarks."""

from __future__ import annotations

from dataclasses import dataclass

from student_manager.domain.value_objects import Grade, normalize_group_name, normalize_person_name


@dataclass(frozen=True, slots=True)
class StudentRecord:
    student_id: int
    first_name: str
    last_name: str
    group: str
    average_grade: float

    def __post_init__(self) -> None:
        if (
            isinstance(self.student_id, bool)
            or not isinstance(self.student_id, int)
            or self.student_id <= 0
        ):
            raise ValueError("student_id повинен бути додатним цілим числом")
        object.__setattr__(self, "first_name", normalize_person_name(self.first_name, "Ім'я"))
        object.__setattr__(self, "last_name", normalize_person_name(self.last_name, "Прізвище"))
        object.__setattr__(self, "group", normalize_group_name(self.group))
        object.__setattr__(self, "average_grade", Grade(self.average_grade).value)

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name}"

    def to_dict(self) -> dict[str, int | str | float]:
        return {
            "student_id": self.student_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "group": self.group,
            "average_grade": self.average_grade,
        }
