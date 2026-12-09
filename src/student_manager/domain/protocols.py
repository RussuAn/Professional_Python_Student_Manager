"""Structural interfaces for dependency inversion and test doubles."""

from __future__ import annotations

from typing import Protocol, TypeVar, runtime_checkable


class HasId(Protocol):
    @property
    def id(self) -> int: ...


T = TypeVar("T", bound=HasId)


@runtime_checkable
class Repository(Protocol[T]):
    def add(self, item: T) -> None: ...
    def get(self, item_id: int) -> T | None: ...
    def all(self) -> list[T]: ...
    def remove(self, item_id: int) -> bool: ...


@runtime_checkable
class Notifier(Protocol):
    def notify(self, message: str) -> bool: ...


class AsyncStudentRepository(Protocol):
    async def get(self, student_id: int) -> object | None: ...
