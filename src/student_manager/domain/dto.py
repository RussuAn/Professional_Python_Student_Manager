"""Typed payload and conversion helpers for the domain layer."""

from typing import TypedDict

from student_manager.domain.entities import StudentEntity
from student_manager.domain.value_objects import Grade, GroupValue


class StudentPayload(TypedDict):
    student_id: int
    first_name: str
    last_name: str
    group_id: int
    group: str
    grades: list[float]


def student_from_payload(data: StudentPayload) -> StudentEntity:
    student = StudentEntity(
        data["student_id"],
        data["first_name"],
        data["last_name"],
        GroupValue(data["group_id"], data["group"]),
    )
    for value in data["grades"]:
        student.record.add_grade(Grade(value))
    return student
