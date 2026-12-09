"""Reusable iterators and generator helpers for streaming student records."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import count, islice

from student_manager.processing.records import StudentRecord


class BatchIterator(Iterator[list[StudentRecord]]):
    def __init__(self, students: Iterable[StudentRecord], size: int) -> None:
        if size <= 0:
            raise ValueError("Розмір пакета має бути додатним")
        self._iterator = iter(students)
        self._size = size

    def __iter__(self) -> BatchIterator:
        return self

    def __next__(self) -> list[StudentRecord]:
        batch = list(islice(self._iterator, self._size))
        if not batch:
            raise StopIteration
        return batch


def batched_students(students: Iterable[StudentRecord], size: int) -> Iterator[list[StudentRecord]]:
    yield from BatchIterator(students, size)


def infinite_ids() -> Iterator[int]:
    yield from count(1)
