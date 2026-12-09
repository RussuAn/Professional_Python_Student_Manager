"""Validated value objects shared by the domain and persistence layers."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


def normalize_person_name(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} не може бути порожнім")
    return cleaned


def normalize_group_name(value: str) -> str:
    cleaned = value.strip().upper()
    if not cleaned:
        raise ValueError("Назва групи не може бути порожньою")
    return cleaned


@dataclass(frozen=True, slots=True)
class Grade:
    """A finite academic grade on the 0–100 scale."""

    value: float

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not isfinite(float(self.value)):
            raise ValueError("Бал має бути скінченним числом")
        numeric = float(self.value)
        if not 0 <= numeric <= 100:
            raise ValueError("Бал має належати діапазону від 0 до 100")
        object.__setattr__(self, "value", numeric)

    def __float__(self) -> float:
        return self.value

    def __str__(self) -> str:
        return f"{self.value:.2f}"


@dataclass(frozen=True, slots=True)
class GroupValue:
    """Domain representation of a student group."""

    id: int
    name: str

    def __post_init__(self) -> None:
        if isinstance(self.id, bool) or not isinstance(self.id, int) or self.id <= 0:
            raise ValueError("ID групи має бути додатним цілим числом")
        object.__setattr__(self, "name", normalize_group_name(self.name))

    def __str__(self) -> str:
        return self.name
