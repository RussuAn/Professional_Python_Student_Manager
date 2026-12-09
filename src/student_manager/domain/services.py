"""Domain services with injected repository and notification dependencies."""

from __future__ import annotations

from dataclasses import dataclass, field

from student_manager.domain.entities import StudentEntity
from student_manager.domain.protocols import AsyncStudentRepository, Notifier
from student_manager.domain.registry import StudentRegistry
from student_manager.domain.value_objects import Grade, GroupValue


class ConsoleNotifier:
    def notify(self, message: str) -> bool:
        print(f"Повідомлення: {message}")
        return True


@dataclass(slots=True)
class MemoryNotifier:
    messages: list[str] = field(default_factory=list)

    def notify(self, message: str) -> bool:
        self.messages.append(message)
        return True


class DomainStudentService:
    def __init__(self, registry: StudentRegistry, notifier: Notifier | None = None) -> None:
        self._registry = registry
        self._notifier = notifier

    def register(self, student: StudentEntity) -> StudentEntity:
        self._registry.add(student)
        if self._notifier is not None:
            self._notifier.notify(f"Student registered: {student.id}")
        return student

    def add_grade(self, student_id: int, value: float) -> None:
        student = self._registry[student_id]
        student.record.add_grade(Grade(value))
        if self._notifier is not None:
            self._notifier.notify(f"Grade added: {student_id}")

    def edit_student(
        self,
        student_id: int,
        *,
        first_name: str | None = None,
        last_name: str | None = None,
        group: GroupValue | None = None,
    ) -> StudentEntity:
        student = self._registry.edit(
            student_id, first_name=first_name, last_name=last_name, group=group
        )
        if self._notifier is not None:
            self._notifier.notify(f"Student updated: {student_id}")
        return student


class AsyncStudentService:
    def __init__(self, repository: AsyncStudentRepository) -> None:
        self._repository = repository

    async def load(self, student_id: int) -> object | None:
        if isinstance(student_id, bool) or student_id <= 0:
            raise ValueError("student_id must be a positive integer")
        return await self._repository.get(student_id)
