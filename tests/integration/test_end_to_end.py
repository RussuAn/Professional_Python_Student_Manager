import logging
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from student_manager.domain.entities import StudentEntity
from student_manager.domain.registry import StudentRegistry
from student_manager.domain.reporting import TableReport
from student_manager.domain.repositories import InMemoryRepository
from student_manager.domain.services import AsyncStudentService, DomainStudentService
from student_manager.domain.value_objects import GroupValue
from student_manager.import_export.models import ImportStatistics
from student_manager.import_export.services import iter_valid_students
from student_manager.models import Base, Group, Student
from student_manager.repositories import GroupRepository, StudentRepository
from student_manager.services import StudentService


@pytest.fixture
def db_session(tmp_path: Path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'integration.db').as_posix()}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as session:
        yield session
    engine.dispose()


def test_import_validation_to_domain_report(tmp_path: Path) -> None:
    source = tmp_path / "students.csv"
    source.write_text(
        "student_id,first_name,last_name,group,average_grade\n"
        "1,Марія,Дорош,ФЕП-32,86.5\n"
        "2,Соломія,Климчук,ФЕП-32,91.5\n",
        encoding="utf-8",
    )
    records = list(
        iter_valid_students(
            source,
            ImportStatistics(),
            skip_invalid=False,
            logger=logging.getLogger("integration"),
        )
    )
    repository = InMemoryRepository[StudentEntity]()
    registry = StudentRegistry(repository)
    service = DomainStudentService(registry)
    for record in records:
        entity = StudentEntity(
            record.student_id,
            record.first_name,
            record.last_name,
            GroupValue(record.student_id, record.group),
        )
        from student_manager.domain.value_objects import Grade
        entity.record.add_grade(Grade(record.average_grade))
        service.register(entity)
    report = TableReport().render(list(registry))
    assert "Дорош Марія" in report
    assert "Климчук Соломія" in report
    assert registry.average_grade() == pytest.approx(89.0)


def test_database_repositories_and_service_work_together(db_session) -> None:
    groups = GroupRepository(db_session)
    group = groups.add("феп-32")
    students = StudentRepository(db_session)
    students.add_many(
        [
            Student(first_name="Марія", last_name="Дорош", group_id=group.id, average_grade=86.5),
            Student(first_name="Соломія", last_name="Климчук", group_id=group.id, average_grade=91.5),
        ]
    )
    db_session.commit()
    service = StudentService(db_session)
    assert service.group_average(group.id) == pytest.approx(89.0)
    assert service.best_student().last_name == "Климчук"


@pytest.mark.asyncio
async def test_async_mock_integration_path() -> None:
    repository = Mock()
    repository.get = AsyncMock(return_value={"student_id": 4, "group": "ФЕП-32"})
    result = await AsyncStudentService(repository).load(4)
    assert result == {"student_id": 4, "group": "ФЕП-32"}
    repository.get.assert_awaited_once_with(4)


def test_csv_import_persists_to_shared_database_transactionally(db_session, tmp_path: Path) -> None:
    from student_manager.import_export.persistence import import_csv_to_database

    source = tmp_path / "records.csv"
    source.write_text(
        "student_id,first_name,last_name,group,average_grade\n"
        "1,Марія,Дорош,ФЕП-32,86.5\n"
        "2,Соломія,Климчук,ФЕП-32,91.5\n"
        "3,Іван,Тест,ФЕП-31,invalid\n",
        encoding="utf-8",
    )
    stats = ImportStatistics()
    imported = import_csv_to_database(
        db_session,
        source,
        stats,
        skip_invalid=True,
        logger=logging.getLogger("db-import-test"),
    )
    assert imported == 2
    assert (stats.total, stats.valid, stats.invalid) == (3, 2, 1)
    assert len(StudentRepository(db_session).get_all()) == 2
    assert [group.name for group in GroupRepository(db_session).get_all()] == ["ФЕП-32"]


def test_strict_csv_database_import_rolls_back_everything(db_session, tmp_path: Path) -> None:
    from student_manager.import_export.exceptions import RecordValidationError
    from student_manager.import_export.persistence import import_csv_to_database

    source = tmp_path / "strict.csv"
    source.write_text(
        "student_id,first_name,last_name,group,average_grade\n"
        "1,Марія,Дорош,ФЕП-32,86.5\n"
        "2,Іван,Тест,ФЕП-31,invalid\n",
        encoding="utf-8",
    )
    with pytest.raises(RecordValidationError):
        import_csv_to_database(
            db_session,
            source,
            ImportStatistics(),
            skip_invalid=False,
        )
    assert StudentRepository(db_session).get_all() == []
    assert GroupRepository(db_session).get_all() == []
