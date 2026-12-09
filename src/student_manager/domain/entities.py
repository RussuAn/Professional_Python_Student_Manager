"""Object-oriented domain entities used by the in-memory domain workflow."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from student_manager.domain.value_objects import Grade, GroupValue, normalize_person_name


@dataclass(slots=True)
class AcademicRecord:
    """Composition object that stores a student's grade history."""

    _grades: list[Grade] = field(default_factory=list, init=False, repr=False)

    def add_grade(self, grade: Grade) -> None:
        self._grades.append(grade)

    @property
    def grades(self) -> tuple[Grade, ...]:
        return tuple(self._grades)

    @property
    def average(self) -> float | None:
        if not self._grades:
            return None
        return sum(float(grade) for grade in self._grades) / len(self._grades)

    @property
    def minimum(self) -> float | None:
        return min((float(grade) for grade in self._grades), default=None)

    @property
    def maximum(self) -> float | None:
        return max((float(grade) for grade in self._grades), default=None)

    def __len__(self) -> int:
        return len(self._grades)

    def __iter__(self) -> Iterator[Grade]:
        return iter(self._grades)


class StudentEntity:
    """Domain entity demonstrating encapsulation, properties and composition."""

    def __init__(
        self,
        student_id: int,
        first_name: str,
        last_name: str,
        group: GroupValue,
    ) -> None:
        if isinstance(student_id, bool) or not isinstance(student_id, int) or student_id <= 0:
            raise ValueError("ID студента має бути додатним")
        self._id = student_id
        self.first_name = first_name
        self.last_name = last_name
        self.group = group
        self._record = AcademicRecord()

    @property
    def id(self) -> int:
        return self._id

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str) -> None:
        self._first_name = normalize_person_name(value, "Ім'я")

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str) -> None:
        self._last_name = normalize_person_name(value, "Прізвище")

    @property
    def record(self) -> AcademicRecord:
        return self._record

    @property
    def average_grade(self) -> float | None:
        return self.record.average

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name}"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.group})"

    def __repr__(self) -> str:
        return (
            f"StudentEntity(id={self.id!r}, first_name={self.first_name!r}, "
            f"last_name={self.last_name!r}, group={self.group!r})"
        )
