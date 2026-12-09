"""Polymorphic report strategies based on an abstract base class."""
from abc import ABC, abstractmethod
from collections.abc import Sequence

from student_manager.domain.entities import StudentEntity


class StudentReport(ABC):
    def __init__(self, title: str) -> None:
        self.title = title

    @abstractmethod
    def render(self, students: Sequence[StudentEntity]) -> str: ...


class TableReport(StudentReport):
    def __init__(self) -> None:
        super().__init__("РЕЄСТР СТУДЕНТІВ")

    def render(self, students: Sequence[StudentEntity]) -> str:
        header = (
            f"{self.title}\n"
            f"{'ID':<5} {'Прізвище та ім’я':<25} "
            f"{'Група':<10} {'Середній бал':>12}"
        )
        lines = [header]
        for student in students:
            grade = "немає" if student.average_grade is None else f"{student.average_grade:.2f}"
            lines.append(
                f"{student.id:<5} {student.full_name:<25} "
                f"{student.group.name:<10} {grade:>12}"
            )
        if not students:
            lines.append("Студентів немає.")
        return "\n".join(lines)


class BriefReport(StudentReport):
    def __init__(self) -> None:
        super().__init__("КОРОТКИЙ ЗВІТ")

    def render(self, students: Sequence[StudentEntity]) -> str:
        return f"{self.title}: студентів — {len(students)}"


class ReportingService:
    def __init__(self, registry, report: StudentReport) -> None:
        self._registry = registry
        self._report = report

    def create_report(self) -> str:
        return self._report.render(list(self._registry))
