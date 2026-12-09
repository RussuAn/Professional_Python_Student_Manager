from unittest.mock import AsyncMock, MagicMock, Mock

import pytest

from student_manager.domain.dto import StudentPayload, student_from_payload
from student_manager.domain.entities import AcademicRecord, StudentEntity
from student_manager.domain.protocols import Repository
from student_manager.domain.registry import StudentRegistry
from student_manager.domain.reporting import BriefReport, TableReport
from student_manager.domain.repositories import InMemoryRepository
from student_manager.domain.services import AsyncStudentService, DomainStudentService, MemoryNotifier
from student_manager.domain.value_objects import Grade, GroupValue


@pytest.fixture
def group() -> GroupValue:
    return GroupValue(1, " феп-32 ")


@pytest.fixture
def student(group: GroupValue) -> StudentEntity:
    value = StudentEntity(1, " Марія ", " Дорош ", group)
    value.record.add_grade(Grade(86.5))
    value.record.add_grade(Grade(91.5))
    return value


def test_value_objects_validate_and_normalize(group: GroupValue) -> None:
    assert group.name == "ФЕП-32"
    assert Grade(100).value == 100.0
    with pytest.raises(ValueError):
        Grade(float("nan"))
    with pytest.raises(ValueError):
        GroupValue(0, "ФЕП-32")


def test_academic_record_composition(student: StudentEntity) -> None:
    assert len(student.record) == 2
    assert student.record.average == pytest.approx(89.0)
    assert student.record.minimum == 86.5
    assert student.record.maximum == 91.5
    assert [grade.value for grade in student.record] == [86.5, 91.5]


def test_student_properties_and_dunder_methods(student: StudentEntity) -> None:
    assert student.id == 1
    assert student.full_name == "Дорош Марія"
    assert "ФЕП-32" in str(student)
    assert "StudentEntity" in repr(student)
    with pytest.raises(ValueError):
        student.first_name = "  "


def test_registry_protocol_and_dunder_methods(student: StudentEntity) -> None:
    repository = InMemoryRepository[StudentEntity]()
    assert isinstance(repository, Repository)
    registry = StudentRegistry(repository)
    registry.add(student)
    assert len(registry) == 1
    assert 1 in registry
    assert registry[1] is student
    assert registry.best_student() is student
    assert registry.average_grade() == pytest.approx(89.0)
    assert registry.search(last_name="дорош") == [student]
    with pytest.raises(KeyError):
        _ = registry[999]


def test_registry_edit_and_missing_student(student: StudentEntity, group: GroupValue) -> None:
    registry = StudentRegistry(InMemoryRepository[StudentEntity]())
    registry.add(student)
    updated = registry.edit(1, first_name="Олена", group=group)
    assert updated.first_name == "Олена"
    with pytest.raises(KeyError):
        registry.edit(42, first_name="Іван")


def test_domain_service_dependency_injection(student: StudentEntity) -> None:
    repository = Mock(spec=InMemoryRepository)
    repository.add.return_value = None
    notifier = Mock()
    notifier.notify.return_value = True
    registry = Mock(spec=StudentRegistry)
    registry.add.return_value = None
    service = DomainStudentService(registry, notifier)
    assert service.register(student) is student
    registry.add.assert_called_once_with(student)
    notifier.notify.assert_called_once_with("Student registered: 1")


def test_notifier_failure_path(student: StudentEntity) -> None:
    registry = Mock(spec=StudentRegistry)
    registry.add.return_value = None
    notifier = MagicMock()
    notifier.notify.side_effect = RuntimeError("notification unavailable")
    service = DomainStudentService(registry, notifier)
    with pytest.raises(RuntimeError, match="notification unavailable"):
        service.register(student)
    registry.add.assert_called_once_with(student)


@pytest.mark.asyncio
async def test_async_service_uses_async_mock(student: StudentEntity) -> None:
    repository = Mock()
    repository.get = AsyncMock(return_value=student)
    service = AsyncStudentService(repository)
    assert await service.load(1) is student
    repository.get.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_async_service_rejects_invalid_id_before_await() -> None:
    repository = Mock()
    repository.get = AsyncMock()
    with pytest.raises(ValueError, match="positive"):
        await AsyncStudentService(repository).load(0)
    repository.get.assert_not_awaited()


def test_typed_dict_payload_conversion(group: GroupValue) -> None:
    payload: StudentPayload = {
        "student_id": 7,
        "first_name": "Софія",
        "last_name": "Коваль",
        "group_id": group.id,
        "group": group.name,
        "grades": [80, 90],
    }
    student = student_from_payload(payload)
    assert student.average_grade == pytest.approx(85)


def test_abstract_report_strategies(student: StudentEntity) -> None:
    registry = StudentRegistry(InMemoryRepository[StudentEntity]())
    registry.add(student)
    assert "Дорош Марія" in TableReport().render(list(registry))
    assert "студентів — 1" in BriefReport().render(list(registry))
    assert "студентів — 0" in BriefReport().render([])


def test_composition_and_inheritance_experiment() -> None:
    from student_manager.domain.experiments import (
        CsvParser,
        CsvProcessor,
        Processor,
        StudentValidator,
    )

    text = (
        "student_id,first_name,last_name,group_id,group,average_grade\n"
        "1,Марія,Дорош,1,ФЕП-32,86.5\n"
        "2,Данило,Левицький,2,ФЕП-31,95\n"
    )
    inherited = CsvProcessor().process(text)
    composed = Processor(CsvParser(), StudentValidator(), TableReport()).process(text)
    brief = Processor(CsvParser(), StudentValidator(), BriefReport()).process(text)
    assert inherited == composed
    assert "студентів — 2" in brief


def test_domain_services_add_grade_edit_and_notifiers(student: StudentEntity, group: GroupValue) -> None:
    from student_manager.domain.services import ConsoleNotifier

    registry = StudentRegistry(InMemoryRepository[StudentEntity]())
    registry.add(student)
    notifier = MemoryNotifier()
    service = DomainStudentService(registry, notifier)
    service.add_grade(1, 95)
    updated = service.edit_student(1, first_name="Ірина")
    assert updated.first_name == "Ірина"
    assert updated.average_grade == pytest.approx((86.5 + 91.5 + 95) / 3)
    assert len(notifier.messages) == 2
    assert ConsoleNotifier().notify("test") is True


def test_domain_repository_remove_and_empty_registry() -> None:
    repository = InMemoryRepository[StudentEntity]()
    registry = StudentRegistry(repository)
    assert repository.remove(100) is False
    assert len(registry) == 0
    assert registry.average_grade() is None
    assert registry.best_student() is None
    assert registry.search() == []


def test_empty_table_report_and_academic_record_boundaries() -> None:
    from student_manager.domain.entities import AcademicRecord

    record = AcademicRecord()
    assert record.average is None
    assert record.minimum is None
    assert record.maximum is None
    assert "Студентів немає" in TableReport().render([])
