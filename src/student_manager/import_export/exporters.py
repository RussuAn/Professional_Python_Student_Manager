"""Streaming JSON export with atomic replacement after successful completion."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path

from student_manager.import_export.exceptions import DataExportError
from student_manager.import_export.models import ImportStatistics
from student_manager.processing.records import StudentRecord


def export_json_atomic(
    students: Iterable[StudentRecord],
    destination: Path,
    stats: ImportStatistics,
) -> None:
    temporary: Path | None = None
    exported_count = 0
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=destination.parent,
            prefix=".students-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write("[\n")
            first = True
            for student in students:
                if not first:
                    stream.write(",\n")
                json.dump(student.to_dict(), stream, ensure_ascii=False, indent=2)
                exported_count += 1
                first = False
            stream.write("\n]\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
        stats.exported += exported_count
    except OSError as error:
        raise DataExportError(f"Не вдалося виконати atomic export до {destination}") from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
