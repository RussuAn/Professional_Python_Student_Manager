"""Collection-oriented operations from Lab 02, operating on the shared record type."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterable

from student_manager.processing.decorators import measure_time
from student_manager.processing.records import StudentRecord


def sample_students() -> list[StudentRecord]:
    return [
        StudentRecord(1, "Марія", "Дорош", "ФЕП-32", 86.5),
        StudentRecord(2, "Данило", "Левицький", "ФЕП-31", 95.0),
        StudentRecord(3, "Соломія", "Климчук", "ФЕП-32", 91.5),
        StudentRecord(4, "Остап", "Мазур", "ФЕП-31", 78.0),
        StudentRecord(5, "Олена", "Романюк", "ФЕП-33", 85.0),
        StudentRecord(6, "Тарас", "Дорош", "ФЕП-33", 72.0),
    ]


def get_unique_groups(students: Iterable[StudentRecord]) -> set[str]:
    return {student.group for student in students}


def create_student_index(students: Iterable[StudentRecord]) -> dict[int, StudentRecord]:
    index: dict[int, StudentRecord] = {}
    for student in students:
        if student.student_id in index:
            raise ValueError(f"ID студентів мають бути унікальними: {student.student_id}")
        index[student.student_id] = student
    return index


def find_linear(students: Iterable[StudentRecord], student_id: int) -> StudentRecord | None:
    return next((student for student in students if student.student_id == student_id), None)


def filter_students(
    students: Iterable[StudentRecord],
    predicate: Callable[[StudentRecord], bool],
) -> list[StudentRecord]:
    return [student for student in students if predicate(student)]


def sort_students(
    students: Iterable[StudentRecord],
    key: Callable[[StudentRecord], int | float | str] = (lambda student: student.average_grade),
    reverse: bool = False,
) -> list[StudentRecord]:
    return sorted(students, key=key, reverse=reverse)


def group_students(students: Iterable[StudentRecord]) -> dict[str, list[StudentRecord]]:
    grouped: defaultdict[str, list[StudentRecord]] = defaultdict(list)
    for student in students:
        grouped[student.group].append(student)
    return dict(grouped)


def count_students_by_group(students: Iterable[StudentRecord]) -> Counter[str]:
    return Counter(student.group for student in students)


@measure_time
def calculate_average(students: Iterable[StudentRecord]) -> float | None:
    total = 0.0
    count = 0
    for student in students:
        total += student.average_grade
        count += 1
    return total / count if count else None


def find_best_student(students: Iterable[StudentRecord]) -> StudentRecord | None:
    return max(students, key=lambda student: student.average_grade, default=None)


def calculate_average_values(*values: float) -> float | None:
    return sum(values) / len(values) if values else None


def create_record(**fields: object) -> dict[str, object]:
    return dict(fields)


def create_grade_filter(threshold: float) -> Callable[[StudentRecord], bool]:
    def predicate(student: StudentRecord) -> bool:
        return student.average_grade > threshold

    return predicate
