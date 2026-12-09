"""Versioned cache of group statistics with explicit invalidation on mutations."""

from __future__ import annotations

from dataclasses import replace
from functools import lru_cache

from student_manager.analytics import statistics_python
from student_manager.processing.records import StudentRecord


class CachedStudentRegistry:
    def __init__(self, students: list[StudentRecord] | None = None) -> None:
        self.students = list(students or [])
        self._version = 0

    @lru_cache(maxsize=256)
    def _cached_group_statistics(
        self,
        group: str,
        version: int,
    ) -> tuple[float, float, float, float]:
        grades = [student.average_grade for student in self.students if student.group == group]
        if not grades:
            raise ValueError("Group is empty")
        result = statistics_python(grades)
        return result["average"], result["minimum"], result["maximum"], result["std"]

    def group_statistics(self, group: str) -> tuple[float, float, float, float]:
        return self._cached_group_statistics(group.strip().upper(), self._version)

    def _invalidate(self) -> None:
        self._version += 1
        self._cached_group_statistics.cache_clear()

    def add_student(self, student: StudentRecord) -> None:
        if any(item.student_id == student.student_id for item in self.students):
            raise ValueError("Duplicate student_id")
        self.students.append(student)
        self._invalidate()

    def change_grade(self, student_id: int, grade: float) -> None:
        for index, student in enumerate(self.students):
            if student.student_id == student_id:
                self.students[index] = replace(student, average_grade=grade)
                self._invalidate()
                return
        raise ValueError("Student not found")

    def cache_info(self):
        return self._cached_group_statistics.cache_info()
