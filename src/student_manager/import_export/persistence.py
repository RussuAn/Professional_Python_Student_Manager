"""Adapter that persists the validated CSV stream into the shared SQLite database."""

from __future__ import annotations

import logging
from pathlib import Path

from sqlalchemy.orm import Session

from student_manager.import_export.models import ImportStatistics
from student_manager.import_export.services import iter_valid_students
from student_manager.models import Student
from student_manager.repositories import GroupRepository


def import_csv_to_database(
    session: Session,
    path: Path,
    stats: ImportStatistics,
    *,
    skip_invalid: bool,
    logger: logging.Logger | None = None,
) -> int:
    """Import one CSV file in a single transaction using the shared validator.

    If strict mode encounters an invalid row, or a database constraint fails,
    all groups and students created by this call are rolled back.
    """
    imported = 0
    transaction = session.begin_nested() if session.in_transaction() else session.begin()
    with transaction:
        groups = GroupRepository(session)
        for record in iter_valid_students(
            path,
            stats,
            skip_invalid=skip_invalid,
            logger=logger,
        ):
            group = groups.get_or_create(record.group)
            session.add(
                Student(
                    id=record.student_id,
                    first_name=record.first_name,
                    last_name=record.last_name,
                    group_id=group.id,
                    average_grade=record.average_grade,
                )
            )
            imported += 1
    return imported
