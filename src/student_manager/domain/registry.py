"""In-memory registry that depends on a repository protocol, not its implementation."""

from __future__ import annotations

from collections.abc import Iterator

from student_manager.domain.entities import StudentEntity
from student_manager.domain.protocols import Repository
from student_manager.domain.value_objects import GroupValue


class StudentRegistry:
    def __init__(self, repository: Repository[StudentEntity]) -> None:
        self._repository = repository

    def add(self, student: StudentEntity) -> None:
        self._repository.add(student)

    def get(self, student_id: int) -> StudentEntity | None:
        return self._repository.get(student_id)

    def edit(
        self,
        student_id: int,
        *,
        first_name: str | None = None,
        last_name: str | None = None,
        group: GroupValue | None = None,
    ) -> StudentEntity:
        student = self.get(student_id)
        if student is None:
            raise KeyError(f"Студента з ID {student_id} не знайдено")
        if first_name is not None:
            student.first_name = first_name
        if last_name is not None:
            student.last_name = last_name
        if group is not None:
            student.group = group
        return student

    def search(
        self,
        last_name: str | None = None,
        group: GroupValue | None = None,
    ) -> list[StudentEntity]:
        return [
            student
            for student in self
            if (last_name is None or student.last_name.casefold() == last_name.strip().casefold())
            and (group is None or student.group == group)
        ]

    def average_grade(self) -> float | None:
        grades = [student.average_grade for student in self if student.average_grade is not None]
        return sum(grades) / len(grades) if grades else None

    def best_student(self) -> StudentEntity | None:
        best: StudentEntity | None = None
        for student in self:
            if student.average_grade is not None and (
                best is None or student.average_grade > (best.average_grade or -1.0)
            ):
                best = student
        return best

    def __len__(self) -> int:
        return len(self._repository.all())

    def __iter__(self) -> Iterator[StudentEntity]:
        return iter(self._repository.all())

    def __contains__(self, student_id: int) -> bool:
        return self.get(student_id) is not None

    def __getitem__(self, student_id: int) -> StudentEntity:
        student = self.get(student_id)
        if student is None:
            raise KeyError(student_id)
        return student
