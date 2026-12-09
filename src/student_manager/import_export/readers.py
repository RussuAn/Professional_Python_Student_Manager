"""Streaming CSV reader shared by import/export and lazy processing."""

from __future__ import annotations

import csv
from collections.abc import Iterator
from pathlib import Path

from student_manager.import_export.exceptions import DataImportError

FIELDS = ("student_id", "first_name", "last_name", "group", "average_grade")


def iter_csv_rows(path: Path) -> Iterator[tuple[int, dict[str | None, str | None]]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise DataImportError(f"Неправильний CSV header: {reader.fieldnames}")
            for row in reader:
                yield reader.line_num, row
    except DataImportError:
        raise
    except (OSError, UnicodeError, csv.Error) as error:
        raise DataImportError(f"Не вдалося прочитати CSV: {path}") from error
