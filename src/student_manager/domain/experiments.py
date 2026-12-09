"""Lab 04 demonstrations: dependency injection and composition versus inheritance."""

from __future__ import annotations

import csv
from abc import ABC, abstractmethod
from io import StringIO

from student_manager.domain.dto import StudentPayload, student_from_payload
from student_manager.domain.entities import StudentEntity
from student_manager.domain.protocols import Notifier
from student_manager.domain.registry import StudentRegistry
from student_manager.domain.reporting import BriefReport, StudentReport, TableReport
from student_manager.domain.repositories import InMemoryRepository
from student_manager.domain.services import ConsoleNotifier, DomainStudentService, MemoryNotifier


class CoupledStudentService:
    """Demonstrates the tightly coupled alternative to dependency injection."""

    def __init__(self, registry: StudentRegistry) -> None:
        self._registry = registry
        self._notifier = ConsoleNotifier()

    def add_student(self, data: StudentPayload) -> StudentEntity:
        student = student_from_payload(data)
        self._registry.add(student)
        self._notifier.notify(f"Дані додано до реєстру: {student.id}")
        return student


class CsvParser:
    def parse(self, text: str) -> list[StudentPayload]:
        rows = csv.DictReader(StringIO(text))
        payloads: list[StudentPayload] = []
        for row in rows:
            required = (
                "student_id",
                "first_name",
                "last_name",
                "group_id",
                "group",
                "average_grade",
            )
            if any(row.get(field) is None for field in required):
                raise ValueError("CSV row contains a missing required value")
            payloads.append(
                {
                    "student_id": int(row["student_id"] or "0"),
                    "first_name": row["first_name"] or "",
                    "last_name": row["last_name"] or "",
                    "group_id": int(row["group_id"] or "0"),
                    "group": row["group"] or "",
                    "grades": [float(row["average_grade"] or "nan")],
                }
            )
        return payloads


class StudentValidator:
    def validate(self, payloads: list[StudentPayload]) -> list[StudentEntity]:
        return [student_from_payload(payload) for payload in payloads]


class BaseProcessor(ABC):
    @abstractmethod
    def parse(self, text: str) -> list[StudentPayload]: ...

    def process(self, text: str) -> str:
        students = StudentValidator().validate(self.parse(text))
        return TableReport().render(students)


class CsvProcessor(BaseProcessor):
    def parse(self, text: str) -> list[StudentPayload]:
        return CsvParser().parse(text)


class Processor:
    """Composed pipeline whose parser, validator and formatter are replaceable."""

    def __init__(
        self,
        parser: CsvParser,
        validator: StudentValidator,
        formatter: StudentReport,
    ) -> None:
        self._parser = parser
        self._validator = validator
        self._formatter = formatter

    def process(self, text: str) -> str:
        payloads = self._parser.parse(text)
        students = self._validator.validate(payloads)
        return self._formatter.render(students)


def main() -> None:
    payload: StudentPayload = {
        "student_id": 1,
        "first_name": "Марія",
        "last_name": "Дорош",
        "group_id": 1,
        "group": "ФЕП-32",
        "grades": [86.5],
    }
    coupled_registry = StudentRegistry(InMemoryRepository[StudentEntity]())
    CoupledStudentService(coupled_registry).add_student(payload)

    memory = MemoryNotifier()
    notifier: Notifier = memory
    injected_registry = StudentRegistry(InMemoryRepository[StudentEntity]())
    DomainStudentService(injected_registry, notifier).register(student_from_payload(payload))
    print("Повідомлення через DI:", memory.messages)

    csv_text = (
        "student_id,first_name,last_name,group_id,group,average_grade\n"
        "1,Марія,Дорош,1,ФЕП-32,86.5\n"
        "2,Данило,Левицький,2,ФЕП-31,95\n"
    )
    inherited = CsvProcessor().process(csv_text)
    composed = Processor(CsvParser(), StudentValidator(), TableReport()).process(csv_text)
    brief = Processor(CsvParser(), StudentValidator(), BriefReport()).process(csv_text)
    print("Результати наслідування та композиції збігаються:", inherited == composed)
    print(brief)


if __name__ == "__main__":
    main()
