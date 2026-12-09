"""Named logger configuration without replacing application-wide handlers."""

from __future__ import annotations

import logging
from pathlib import Path

from student_manager.import_export.exceptions import ConfigurationError


def configure_import_logging(path: Path, level: str) -> logging.Logger:
    logger = logging.getLogger("student_manager.import_export")
    logger.setLevel(getattr(logging, level.upper()))
    logger.propagate = False
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        file_handler = logging.FileHandler(path, encoding="utf-8")
        stream_handler = logging.StreamHandler()
        file_handler.setFormatter(formatter)
        stream_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
    except OSError as error:
        raise ConfigurationError(f"Не вдалося створити log: {path}") from error
    return logger
