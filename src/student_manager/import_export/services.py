"""Strict/tolerant streaming import and the YAML-driven export workflow."""

from __future__ import annotations

import logging
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter

from student_manager.import_export.config import load_import_config
from student_manager.import_export.exceptions import ApplicationError, RecordValidationError
from student_manager.import_export.exporters import export_json_atomic
from student_manager.import_export.logging_config import configure_import_logging
from student_manager.import_export.models import ImportStatistics
from student_manager.import_export.readers import iter_csv_rows
from student_manager.import_export.validators import validate_student_row
from student_manager.processing.records import StudentRecord


@contextmanager
def logged_operation(name: str, logger: logging.Logger):
    started = perf_counter()
    logger.info("%s started", name)
    try:
        yield
    except Exception:
        logger.exception("%s failed after %.6f s", name, perf_counter() - started)
        raise
    else:
        logger.info("%s finished in %.6f s", name, perf_counter() - started)


def iter_valid_students(
    path: Path,
    stats: ImportStatistics,
    *,
    skip_invalid: bool,
    logger: logging.Logger | None = None,
) -> Generator[StudentRecord, None, None]:
    active_logger = logger or logging.getLogger("student_manager.import_export")
    for line_number, row in iter_csv_rows(path):
        stats.total += 1
        try:
            student = validate_student_row(row, line_number)
        except RecordValidationError as error:
            stats.invalid += 1
            active_logger.warning(
                "Invalid record at line %s, field=%s: %s",
                error.line_number,
                error.field,
                error,
            )
            if not skip_invalid:
                raise
            continue
        stats.valid += 1
        yield student


def filter_by_minimum(
    students: Iterator[StudentRecord], minimum_grade: float
) -> Iterator[StudentRecord]:
    for student in students:
        if student.average_grade >= minimum_grade:
            yield student


def run_import_export(config_path: Path) -> ImportStatistics:
    config = load_import_config(config_path)
    logger = configure_import_logging(config.log_path, config.log_level)
    stats = ImportStatistics()
    try:
        with logged_operation("Student import/export", logger):
            imported = iter_valid_students(
                config.input_path,
                stats,
                skip_invalid=config.skip_invalid,
                logger=logger,
            )
            export_json_atomic(
                filter_by_minimum(imported, config.minimum_grade),
                config.output_path,
                stats,
            )
    except ApplicationError:
        logger.error(
            "Processing aborted: total=%s, valid=%s, invalid=%s, exported=%s",
            stats.total,
            stats.valid,
            stats.invalid,
            stats.exported,
        )
        raise
    logger.info(
        "Total=%d, valid=%d, invalid=%d, exported=%d",
        stats.total,
        stats.valid,
        stats.invalid,
        stats.exported,
    )
    return stats
