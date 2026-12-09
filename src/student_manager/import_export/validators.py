"""Validation of external student rows before domain conversion."""

from __future__ import annotations

from math import isfinite
from collections.abc import Mapping

from student_manager.import_export.exceptions import RecordValidationError
from student_manager.processing.records import StudentRecord


def validate_student_row(row: Mapping[str | None, str | None], line_number: int) -> StudentRecord:
    required = ("student_id", "first_name", "last_name", "group", "average_grade")
    if None in row or any(row.get(key) is None for key in required):
        raise RecordValidationError("Невірна кількість CSV полів", line_number=line_number)

    raw_id = row.get("student_id")
    try:
        student_id = int(raw_id.strip()) if raw_id is not None else 0
    except (ValueError, TypeError, AttributeError) as error:
        raise RecordValidationError(
            "Некоректний student_id", line_number=line_number, field="student_id"
        ) from error
    if student_id <= 0:
        raise RecordValidationError(
            "student_id повинен бути додатним", line_number=line_number, field="student_id"
        )

    values: dict[str, str] = {}
    for field in ("first_name", "last_name", "group"):
        raw_value = row.get(field)
        value = raw_value.strip() if isinstance(raw_value, str) else ""
        if not value:
            raise RecordValidationError(
                f"Порожнє поле {field}", line_number=line_number, field=field
            )
        values[field] = value

    raw_grade = row.get("average_grade")
    try:
        grade = float(raw_grade.strip()) if raw_grade is not None else float("nan")
    except (ValueError, TypeError, AttributeError) as error:
        raise RecordValidationError(
            "average_grade не є числом", line_number=line_number, field="average_grade"
        ) from error
    if not isfinite(grade) or not 0 <= grade <= 100:
        raise RecordValidationError(
            "average_grade повинен бути в межах 0–100",
            line_number=line_number,
            field="average_grade",
        )

    try:
        return StudentRecord(
            student_id=student_id,
            first_name=values["first_name"],
            last_name=values["last_name"],
            group=values["group"],
            average_grade=grade,
        )
    except ValueError as error:
        raise RecordValidationError(str(error), line_number=line_number) from error
