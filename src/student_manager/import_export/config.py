"""Fail-fast YAML configuration for the CSV-to-JSON pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from student_manager.import_export.exceptions import ConfigurationError


@dataclass(frozen=True, slots=True)
class ImportConfig:
    input_path: Path
    output_path: Path
    log_path: Path
    minimum_grade: float
    skip_invalid: bool
    log_level: str


def load_import_config(path: Path) -> ImportConfig:
    try:
        with path.open("r", encoding="utf-8") as stream:
            raw: Any = yaml.safe_load(stream)
    except (OSError, yaml.YAMLError) as error:
        raise ConfigurationError(f"Не вдалося прочитати YAML: {path}") from error

    try:
        if not isinstance(raw, dict):
            raise ValueError("Корінь YAML повинен бути mapping")
        input_section = raw["input"]
        output_section = raw["output"]
        processing_section = raw["processing"]
        logging_section = raw["logging"]
        input_raw = input_section["path"]
        output_raw = output_section["path"]
        log_raw = logging_section["path"]
        level_raw = logging_section["level"]
        minimum = processing_section["minimum_grade"]
        skip_invalid = processing_section["skip_invalid"]
        path_values = (input_raw, output_raw, log_raw, level_raw)
        if not all(isinstance(value, str) and value.strip() for value in path_values):
            raise ValueError("Шляхи й рівень логування повинні бути непорожніми рядками")
        if type(minimum) not in (int, float) or not 0 <= minimum <= 100:
            raise ValueError("minimum_grade повинен бути числом від 0 до 100")
        if type(skip_invalid) is not bool:
            raise ValueError("skip_invalid повинен бути boolean")
        level = level_raw.upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("Невідомий рівень logging")

        root = path.resolve().parent

        def resolve(value: str) -> Path:
            candidate = Path(value)
            return candidate if candidate.is_absolute() else root / candidate

        input_path = resolve(input_raw)
        output_path = resolve(output_raw)
        log_path = resolve(log_raw)
        if not input_path.is_file():
            raise ValueError(f"Input file не існує: {input_path}")
        if input_path.resolve() == output_path.resolve():
            raise ValueError("Input та output повинні відрізнятися")
        return ImportConfig(input_path, output_path, log_path, float(minimum), skip_invalid, level)
    except (KeyError, TypeError, ValueError) as error:
        raise ConfigurationError(f"Некоректна конфігурація: {error}") from error
