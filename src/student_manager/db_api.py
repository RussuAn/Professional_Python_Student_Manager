"""Parameterized Python DB-API query retained alongside the ORM repository."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def find_students_by_group(
    database_path: Path,
    group_name: str,
) -> list[tuple[str, str, float]]:
    with sqlite3.connect(database_path) as connection:
        cursor = connection.execute(
            """SELECT s.first_name, s.last_name, s.average_grade
               FROM students AS s
               JOIN groups AS g ON s.group_id = g.id
               WHERE g.name = ?
               ORDER BY s.id""",
            (group_name.strip().upper(),),
        )
        return [(first, last, float(grade)) for first, last, grade in cursor.fetchall()]
