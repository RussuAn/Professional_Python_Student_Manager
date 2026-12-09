"""Lazy CSV pipeline reusing the single import reader and validator implementation."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from contextlib import closing
from dataclasses import replace
from heapq import nlargest
from pathlib import Path

from student_manager.import_export.models import ImportStatistics
from student_manager.import_export.services import iter_valid_students
from student_manager.processing.records import StudentRecord


def filter_records(
    students: Iterable[StudentRecord],
    minimum_grade: float = 0.0,
    group: str | None = None,
) -> Iterator[StudentRecord]:
    normalized_group = group.strip().upper() if group else None
    for student in students:
        if student.average_grade >= minimum_grade and (
            normalized_group is None or student.group == normalized_group
        ):
            yield student


def normalize_records(students: Iterable[StudentRecord]) -> Iterator[StudentRecord]:
    for student in students:
        yield replace(
            student,
            first_name=student.first_name.title(),
            last_name=student.last_name.title(),
        )


def search_records(
    students: Iterable[StudentRecord],
    *,
    student_id: int | None = None,
    last_name: str | None = None,
) -> Iterator[StudentRecord]:
    normalized_last_name = last_name.strip().casefold() if last_name else None
    for student in students:
        if student_id is not None and student.student_id != student_id:
            continue
        if (
            normalized_last_name is not None
            and student.last_name.casefold() != normalized_last_name
        ):
            continue
        yield student


def build_pipeline(
    path: Path,
    minimum_grade: float = 0.0,
    group: str | None = None,
    counts: ImportStatistics | None = None,
    *,
    skip_invalid: bool = True,
) -> Iterator[StudentRecord]:
    stats = counts if counts is not None else ImportStatistics()
    source = iter_valid_students(path, stats, skip_invalid=skip_invalid)
    with closing(source):
        yield from normalize_records(filter_records(source, minimum_grade, group))


def read_eager(
    path: Path,
    minimum_grade: float = 0.0,
    group: str | None = None,
    counts: ImportStatistics | None = None,
    *,
    skip_invalid: bool = True,
) -> list[StudentRecord]:
    return list(build_pipeline(path, minimum_grade, group, counts, skip_invalid=skip_invalid))


def top_students(students: Iterable[StudentRecord], limit: int) -> list[StudentRecord]:
    if limit < 0:
        raise ValueError("Кількість студентів не може бути від’ємною")
    return nlargest(
        limit,
        students,
        key=lambda student: (student.average_grade, -student.student_id),
    )
