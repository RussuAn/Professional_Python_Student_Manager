"""SQLAlchemy repositories; persistence queries stay outside the service layer."""

from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from student_manager.models import Group, Student
from student_manager.domain.value_objects import normalize_group_name


class GroupRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, name: str) -> Group:
        group = Group(name=name)
        self.session.add(group)
        self.session.commit()
        self.session.refresh(group)
        return group

    def get_or_create(self, name: str) -> Group:
        normalized = name.strip().upper()
        group = self.get_by_name(normalized)
        if group is not None:
            return group
        group = Group(name=normalized)
        self.session.add(group)
        self.session.flush()
        return group

    def get_by_id(self, group_id: int) -> Group | None:
        return self.session.get(Group, group_id)

    def get_by_name(self, name: str) -> Group | None:
        normalized = normalize_group_name(name).casefold()
        statement = select(Group).order_by(Group.id)

        return next(
            (
                group
                for group in self.session.scalars(statement)
                if normalize_group_name(group.name).casefold() == normalized
            ),
            None,
        )

    def get_all(self) -> list[Group]:
        return list(self.session.scalars(select(Group).order_by(Group.name)))

    def update_name(self, group_id: int, name: str) -> Group | None:
        group = self.get_by_id(group_id)
        if group is None:
            return None
        group.name = name
        self.session.commit()
        self.session.refresh(group)
        return group

    def delete(self, group_id: int) -> bool:
        group = self.get_by_id(group_id)
        if group is None:
            return False
        self.session.delete(group)
        self.session.commit()
        return True


class StudentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, student: Student) -> Student:
        self.session.add(student)
        self.session.commit()
        self.session.refresh(student)
        return student

    def add_many(self, students: Iterable[Student]) -> list[Student]:
        records = list(students)
        self.session.add_all(records)
        self.session.flush()
        return records

    def get_by_id(self, student_id: int) -> Student | None:
        return self.session.get(Student, student_id)

    def get_all(self) -> list[Student]:
        statement = select(Student).options(selectinload(Student.group)).order_by(Student.id)
        return list(self.session.scalars(statement))

    def find_by_last_name(self, surname: str) -> list[Student]:
        normalized = surname.strip().casefold()
        if not normalized:
            return []
        # Python casefold is used because SQLite lower() is ASCII-only for Cyrillic.
        return [
            student
            for student in self.session.scalars(select(Student).order_by(Student.id))
            if student.last_name.casefold() == normalized
        ]

    def find_by_group(self, group_name: str) -> list[Student]:
        statement = (
            select(Student)
            .join(Group)
            .where(Group.name == group_name.strip().upper())
            .order_by(Student.id)
        )
        return list(self.session.scalars(statement))

    def update_grade(self, student_id: int, grade: float) -> Student | None:
        student = self.get_by_id(student_id)
        if student is None:
            return None
        student.average_grade = grade
        self.session.commit()
        self.session.refresh(student)
        return student

    def transfer(self, student_id: int, group_id: int) -> Student | None:
        student = self.get_by_id(student_id)
        if student is None:
            return None
        student.group_id = group_id
        self.session.commit()
        self.session.refresh(student)
        return student

    def delete(self, student_id: int) -> bool:
        student = self.get_by_id(student_id)
        if student is None:
            return False
        self.session.delete(student)
        self.session.commit()
        return True
