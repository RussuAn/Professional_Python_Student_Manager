"""Command-line entry point for the CSV → JSON import/export workflow."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from student_manager.import_export.exceptions import ApplicationError
from student_manager.import_export.services import run_import_export


def main() -> int:
    parser = argparse.ArgumentParser(description="Student Manager — CSV to JSON")
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    args = parser.parse_args()
    try:
        stats = run_import_export(args.config)
    except ApplicationError as error:
        logging.getLogger("student_manager.import_export").error("%s", error)
        return 1
    print(
        f"РЕЗУЛЬТАТ: total={stats.total}; valid={stats.valid}; "
        f"invalid={stats.invalid}; exported={stats.exported}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
