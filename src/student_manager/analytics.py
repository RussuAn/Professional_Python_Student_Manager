"""Baseline and NumPy-optimized statistics for large student datasets."""

from __future__ import annotations

import math
import random
from collections import defaultdict
from collections.abc import Iterable
from heapq import nlargest

import numpy as np

from student_manager.processing.records import StudentRecord

GROUPS = ("ФЕП-31", "ФЕП-32", "ФЕП-33", "ФЕП-34", "ФЕП-35")


def generate_students(count: int, seed: int = 42) -> list[StudentRecord]:
    if count < 0:
        raise ValueError("count must not be negative")
    rng = random.Random(seed)
    return [
        StudentRecord(
            student_id=index + 1,
            first_name=f"Ім'я{index + 1}",
            last_name=f"Прізвище{index + 1}",
            group=GROUPS[index % len(GROUPS)],
            average_grade=round(rng.uniform(60, 100), 4),
        )
        for index in range(count)
    ]


def statistics_python(values: Iterable[float]) -> dict[str, float]:
    total = 0.0
    count = 0
    minimum = math.inf
    maximum = -math.inf
    materialized: list[float] = []
    for value in values:
        numeric = float(value)
        total += numeric
        count += 1
        minimum = min(minimum, numeric)
        maximum = max(maximum, numeric)
        materialized.append(numeric)
    if not count:
        raise ValueError("Cannot calculate statistics for empty data")
    average = total / count
    variance = sum((value - average) ** 2 for value in materialized) / count
    return {
        "average": average,
        "minimum": minimum,
        "maximum": maximum,
        "std": math.sqrt(variance),
    }


def statistics_numpy(values: Iterable[float]) -> dict[str, float]:
    array = np.fromiter((float(value) for value in values), dtype=np.float64)
    if array.size == 0:
        raise ValueError("Cannot calculate statistics for empty data")
    return {
        "average": float(array.mean()),
        "minimum": float(np.min(array)),
        "maximum": float(np.max(array)),
        "std": float(array.std()),
    }


def group_statistics(students: Iterable[StudentRecord]) -> dict[str, dict[str, float]]:
    grouped: defaultdict[str, list[float]] = defaultdict(list)
    for student in students:
        grouped[student.group].append(student.average_grade)
    return {group: statistics_python(grades) for group, grades in grouped.items()}


def find_by_group(students: Iterable[StudentRecord], group: str) -> list[StudentRecord]:
    normalized = group.strip().upper()
    return [student for student in students if student.group == normalized]


def best_student(students: Iterable[StudentRecord]) -> StudentRecord | None:
    return max(students, key=lambda student: student.average_grade, default=None)


def rating(students: Iterable[StudentRecord], top: int = 10) -> list[StudentRecord]:
    if top < 0:
        raise ValueError("top must be nonnegative")
    return nlargest(top, students, key=lambda student: (student.average_grade, -student.student_id))


def grade_score(grade: float, rounds: int = 32) -> float:
    """CPU-bound synthetic transformation used to compare executor overhead."""
    if rounds < 0:
        raise ValueError("rounds must be nonnegative")
    result = grade
    for _ in range(rounds):
        result = math.sin(result) ** 2 + math.cos(result) ** 2 + math.sqrt(abs(result) + 1)
    return result


def sequential_scores(grades: list[float], rounds: int = 32) -> list[float]:
    return [grade_score(grade, rounds) for grade in grades]
