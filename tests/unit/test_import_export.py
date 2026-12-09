import json
import logging
from pathlib import Path
from unittest.mock import Mock

import pytest

from student_manager.import_export.config import load_import_config
from student_manager.import_export.exceptions import (
    ConfigurationError,
    DataImportError,
    RecordValidationError,
)
from student_manager.import_export.exporters import export_json_atomic
from student_manager.import_export.models import ImportStatistics
from student_manager.import_export.readers import iter_csv_rows
from student_manager.import_export.services import (
    iter_valid_students,
    logged_operation,
    run_import_export,
)
from student_manager.import_export.validators import validate_student_row
from student_manager.processing.records import StudentRecord

HEADER = "student_id,first_name,last_name,group,average_grade\n"


def write_config(tmp_path: Path, csv_text: str, *, minimum: int = 60, skip: bool = True) -> Path:
    (tmp_path / "students.csv").write_text(csv_text, encoding="utf-8")
    config = tmp_path / "config.yaml"
    config.write_text(
        "input:\n  path: students.csv\n"
        "output:\n  path: output.json\n"
        "processing:\n"
        f"  minimum_grade: {minimum}\n"
        f"  skip_invalid: {'true' if skip else 'false'}\n"
        "logging:\n  level: INFO\n  path: app.log\n",
        encoding="utf-8",
    )
    return config


def test_csv_reader_and_validated_record(tmp_path: Path) -> None:
    path = tmp_path / "rows.csv"
    path.write_text(HEADER + "1,Марія,Дорош,ФЕП-32,86.5\n", encoding="utf-8")
    line, row = next(iter_csv_rows(path))
    student = validate_student_row(row, line)
    assert student == StudentRecord(1, "Марія", "Дорош", "ФЕП-32", 86.5)


@pytest.mark.parametrize(
    "row",
    [
        {"student_id": "abc", "first_name": "А", "last_name": "Б", "group": "Г", "average_grade": "90"},
        {"student_id": "0", "first_name": "А", "last_name": "Б", "group": "Г", "average_grade": "90"},
        {"student_id": "1", "first_name": "", "last_name": "Б", "group": "Г", "average_grade": "90"},
        {"student_id": "1", "first_name": "А", "last_name": "Б", "group": "Г", "average_grade": "nan"},
        {"student_id": "1", "first_name": "А", "last_name": "Б", "group": "Г", "average_grade": "101"},
    ],
)
def test_invalid_csv_rows_raise_record_error(row) -> None:
    with pytest.raises(RecordValidationError):
        validate_student_row(row, 2)


def test_wrong_header_and_missing_file(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.csv"
    wrong.write_text("id,name\n1,Марія\n", encoding="utf-8")
    with pytest.raises(DataImportError, match="header"):
        next(iter_csv_rows(wrong))
    with pytest.raises(DataImportError):
        next(iter_csv_rows(tmp_path / "missing.csv"))


def test_tolerant_import_counts_and_logs(tmp_path: Path) -> None:
    path = tmp_path / "rows.csv"
    path.write_text(
        HEADER
        + "1,Марія,Дорош,ФЕП-32,86.5\n"
        + "2,Іван,Тест,ФЕП-32,error\n"
        + "3,Соломія,Климчук,ФЕП-32,91.5\n",
        encoding="utf-8",
    )
    stats = ImportStatistics()
    logger = Mock(spec=logging.Logger)
    records = list(iter_valid_students(path, stats, skip_invalid=True, logger=logger))
    assert [record.student_id for record in records] == [1, 3]
    assert (stats.total, stats.valid, stats.invalid) == (3, 2, 1)
    logger.warning.assert_called_once()


def test_strict_import_stops_at_invalid_record(tmp_path: Path) -> None:
    path = tmp_path / "rows.csv"
    path.write_text(HEADER + "1,Марія,Дорош,ФЕП-32,90\n2,Іван,Тест,ФЕП-32,error\n", encoding="utf-8")
    stats = ImportStatistics()
    with pytest.raises(RecordValidationError):
        list(iter_valid_students(path, stats, skip_invalid=False))
    assert stats.total == 2
    assert stats.valid == 1
    assert stats.invalid == 1


def test_yaml_config_and_full_import_export(tmp_path: Path) -> None:
    config = write_config(
        tmp_path,
        HEADER
        + "1,Марія,Дорош,ФЕП-32,86.5\n"
        + "2,Данило,Левицький,ФЕП-31,95\n"
        + "3,Іван,Тест,ФЕП-32,error\n"
        + "4,Олена,Романюк,ФЕП-33,40\n",
    )
    loaded = load_import_config(config)
    assert loaded.minimum_grade == 60
    stats = run_import_export(config)
    assert (stats.total, stats.valid, stats.invalid, stats.exported) == (4, 3, 1, 2)
    output = json.loads((tmp_path / "output.json").read_text(encoding="utf-8"))
    assert [record["student_id"] for record in output] == [1, 2]
    assert "Invalid record" in (tmp_path / "app.log").read_text(encoding="utf-8")


def test_bad_yaml_configuration_rejected(tmp_path: Path) -> None:
    config = tmp_path / "bad.yaml"
    config.write_text("processing: [wrong]", encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_import_config(config)


def test_atomic_export_preserves_previous_file_on_failure(tmp_path: Path) -> None:
    destination = tmp_path / "students.json"
    destination.write_text('{"previous": true}', encoding="utf-8")
    stats = ImportStatistics()

    def broken_records():
        yield StudentRecord(1, "Марія", "Дорош", "ФЕП-32", 90)
        raise RuntimeError("generator failed")

    with pytest.raises(RuntimeError, match="generator failed"):
        export_json_atomic(broken_records(), destination, stats)
    assert destination.read_text(encoding="utf-8") == '{"previous": true}'
    assert not list(tmp_path.glob(".students-*.tmp"))


def test_export_json_counts_records(tmp_path: Path) -> None:
    destination = tmp_path / "nested" / "students.json"
    stats = ImportStatistics()
    records = [StudentRecord(1, "Марія", "Дорош", "ФЕП-32", 90)]
    export_json_atomic(records, destination, stats)
    assert json.loads(destination.read_text(encoding="utf-8"))[0]["group"] == "ФЕП-32"
    assert stats.exported == 1


def test_logged_operation_records_success_and_failure() -> None:
    logger = Mock(spec=logging.Logger)
    with logged_operation("success", logger):
        pass
    logger.info.assert_called()
    logger.exception.assert_not_called()
    with pytest.raises(RuntimeError):
        with logged_operation("failure", logger):
            raise RuntimeError("failed")
    logger.exception.assert_called_once()


def test_strict_pipeline_keeps_previous_output(tmp_path: Path) -> None:
    config = write_config(
        tmp_path,
        HEADER + "1,Марія,Дорош,ФЕП-32,90\n2,Іван,Тест,ФЕП-32,error\n",
        skip=False,
    )
    destination = tmp_path / "output.json"
    destination.write_text('{"previous": true}', encoding="utf-8")
    with pytest.raises(RecordValidationError):
        run_import_export(config)
    assert destination.read_text(encoding="utf-8") == '{"previous": true}'


@pytest.mark.parametrize(
    "yaml_text",
    [
        "- item\n",
        "input: {}\noutput: {}\nprocessing: {}\nlogging: {}\n",
        "input:\n  path: missing.csv\noutput:\n  path: out.json\nprocessing:\n  minimum_grade: 60\n  skip_invalid: true\nlogging:\n  level: INFO\n  path: app.log\n",
    ],
)
def test_yaml_invalid_structure_and_paths(tmp_path: Path, yaml_text: str) -> None:
    config = tmp_path / "config.yaml"
    config.write_text(yaml_text, encoding="utf-8")
    with pytest.raises(ConfigurationError):
        load_import_config(config)


def test_yaml_rejects_same_input_and_output_path(tmp_path: Path) -> None:
    source = tmp_path / "students.csv"
    source.write_text(HEADER + "1,Марія,Дорош,ФЕП-32,90\n", encoding="utf-8")
    config = tmp_path / "config.yaml"
    config.write_text(
        "input:\n  path: students.csv\n"
        "output:\n  path: students.csv\n"
        "processing:\n  minimum_grade: 60\n  skip_invalid: true\n"
        "logging:\n  level: INFO\n  path: app.log\n",
        encoding="utf-8",
    )
    with pytest.raises(ConfigurationError, match="повинні відрізнятися"):
        load_import_config(config)
