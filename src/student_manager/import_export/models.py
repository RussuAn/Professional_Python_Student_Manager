"""Import counters shared by streaming pipeline stages."""

from dataclasses import dataclass


@dataclass(slots=True)
class ImportStatistics:
    total: int = 0
    valid: int = 0
    invalid: int = 0
    exported: int = 0
