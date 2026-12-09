"""Interactive console entry point for the persistent student management system."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy.engine import make_url

from student_manager.config import get_settings
from student_manager.database import engine_from_url, make_session_factory
from student_manager.db_api import find_students_by_group
from student_manager.models import Base, Student
from student_manager.repositories import GroupRepository, StudentRepository
from student_manager.services import StudentService, transfer_students


def _print_students(students: list[Student]) -> None:
    if not students:
        print("Студентів не знайдено.")
        return
    print(f"{'ID':<6} {'Прізвище та ім’я':<30} {'Група':<12} {'Середній бал':>12}")
    print("-" * 64)
    for student in students:
        group_name = student.group.name if student.group else str(student.group_id)
        print(
            f"{student.id:<6} {student.full_name:<30} "
            f"{group_name:<12} {student.average_grade:>12.2f}"
        )


def _read_grade(prompt: str = "Середній бал (0–100): ") -> float:
    raw = input(prompt).strip().replace(",", ".")
    try:
        return float(raw)
    except ValueError as error:
        raise ValueError("Середній бал потрібно ввести числом") from error


def _print_menu() -> None:
    print(
        "\nСИСТЕМА ОБЛІКУ СТУДЕНТІВ\n"
        "1. Додати студента\n"
        "2. Показати всіх студентів\n"
        "3. Знайти студента за ID\n"
        "4. Знайти за прізвищем\n"
        "5. Показати студентів групи\n"
        "6. Визначити найкращого студента\n"
        "7. Обчислити середній бал групи\n"
        "8. Змінити середній бал\n"
        "9. Перевести студента до іншої групи\n"
        "10. Видалити студента\n"
        "0. Завершити роботу"
    )


def main() -> None:
    settings = get_settings()
    engine = engine_from_url(settings.database_url)
    Base.metadata.create_all(engine)
    session_factory = make_session_factory(engine)
    try:
        with session_factory() as session:
            groups = GroupRepository(session)
            students = StudentRepository(session)
            service = StudentService(session)
            while True:
                _print_menu()
                command = input("Оберіть дію: ").strip()
                try:
                    if command == "0":
                        print("Роботу завершено.")
                        break
                    if command == "1":
                        first_name = input("Ім'я: ")
                        last_name = input("Прізвище: ")
                        group_name = input("Група: ")
                        grade = _read_grade()
                        group = groups.get_by_name(group_name) or groups.add(group_name)
                        student = Student(
                            first_name=first_name,
                            last_name=last_name,
                            group_id=group.id,
                            average_grade=grade,
                        )
                        students.add(student)
                        print(f"Додано: {student.full_name} (ID {student.id}).")
                    elif command == "2":
                        _print_students(students.get_all())
                    elif command == "3":
                        student_id = int(input("ID студента: "))
                        student = students.get_by_id(student_id)
                        _print_students([student] if student else [])
                    elif command == "4":
                        _print_students(students.find_by_last_name(input("Прізвище: ")))
                    elif command == "5":
                        _print_students(students.find_by_group(input("Група: ")))
                    elif command == "6":
                        best = service.best_student()
                        _print_students([best] if best else [])
                    elif command == "7":
                        group = groups.get_by_name(input("Група: "))
                        if group is None:
                            print("Групу не знайдено.")
                        else:
                            average = service.group_average(group.id)
                            formatted = f"{average:.2f}" if average is not None else "немає даних"
                            print("Середній бал:", formatted)
                    elif command == "8":
                        student_id = int(input("ID студента: "))
                        new_grade = _read_grade("Новий середній бал: ")
                        updated = students.update_grade(student_id, new_grade)
                        print("Оцінку оновлено." if updated else "Студента не знайдено.")
                    elif command == "9":
                        student_id = int(input("ID студента: "))
                        group = groups.get_by_name(input("Нова група: "))
                        if group is None:
                            new_group_name = input("Групу не знайдено. Введіть назву нової групи: ")
                            group = groups.add(new_group_name)
                        transfer_students(session, [student_id], group.id)
                        print("Студента переведено.")
                    elif command == "10":
                        student_id = int(input("ID студента: "))
                        deleted = students.delete(student_id)
                        print("Студента видалено." if deleted else "Студента не знайдено.")
                    else:
                        print("Оберіть пункт від 0 до 10.")
                except (ValueError, TypeError) as error:
                    session.rollback()
                    print(f"Помилка: {error}")
            # Keep the raw DB-API query available for the Lab 07 demonstration.
            parsed = make_url(settings.database_url)
            if parsed.get_backend_name() == "sqlite" and parsed.database not in (
                None, "", ":memory:"
            ):
                db_api_rows = find_students_by_group(Path(parsed.database), "ФЕП-32")
                print("DB-API приклад для ФЕП-32:", db_api_rows)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
