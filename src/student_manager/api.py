"""REST API for students and groups; synchronous DB work runs in FastAPI's threadpool."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from student_manager.config import get_settings
from student_manager.database import engine_from_url
from student_manager.dependencies import get_session
from student_manager.models import Base, Group, Student
from student_manager.repositories import GroupRepository, StudentRepository
from student_manager.schemas import (
    GroupCreate,
    GroupResponse,
    GroupStatistics,
    StudentCreate,
    StudentResponse,
    StudentUpdate,
)
from student_manager.services import StudentService


@asynccontextmanager
async def lifespan(_app: FastAPI):
    engine = engine_from_url(get_settings().database_url)
    Base.metadata.create_all(engine)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(
    title="Student Manager REST API",
    version="1.0.0",
    description="API для системи обліку студентів, груп та академічної успішності.",
    lifespan=lifespan,
)
DB = Annotated[Session, Depends(get_session)]


def require_group(session: Session, group_id: int) -> Group:
    group = GroupRepository(session).get_by_id(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    return group


def require_student(session: Session, student_id: int) -> Student:
    student = StudentRepository(session).get_by_id(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/groups", response_model=GroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(payload: GroupCreate, session: DB) -> Group:
    repository = GroupRepository(session)
    if repository.get_by_name(payload.name):
        raise HTTPException(status_code=409, detail="Group already exists")
    try:
        return repository.add(payload.name)
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(status_code=409, detail="Group already exists") from error


@app.get("/groups", response_model=list[GroupResponse])
def list_groups(session: DB) -> list[Group]:
    return GroupRepository(session).get_all()


@app.get("/students", response_model=list[StudentResponse])
def list_students(
    session: DB,
    group_id: int | None = Query(default=None, gt=0),
    last_name: str | None = Query(default=None, min_length=1, max_length=100),
    min_grade: float | None = Query(default=None, ge=0, le=100),
) -> list[Student]:
    repository = StudentRepository(session)
    students = repository.get_all()
    if group_id is not None:
        students = [student for student in students if student.group_id == group_id]
    if last_name is not None:
        normalized = last_name.strip().casefold()
        students = [student for student in students if student.last_name.casefold() == normalized]
    if min_grade is not None:
        students = [student for student in students if student.average_grade >= min_grade]
    return students


@app.get("/students/best", response_model=StudentResponse | None)
def best_student(session: DB) -> Student | None:
    return StudentService(session).best_student()


@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, session: DB) -> Student:
    return require_student(session, student_id)


@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, session: DB) -> Student:
    require_group(session, payload.group_id)
    student = Student(**payload.model_dump())
    try:
        return StudentRepository(session).add(student)
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Student violates database constraint",
        ) from error


@app.patch("/students/{student_id}", response_model=StudentResponse)
def patch_student(student_id: int, payload: StudentUpdate, session: DB) -> Student:
    student = require_student(session, student_id)
    updates = payload.model_dump(exclude_unset=True)
    if "group_id" in updates and updates["group_id"] is not None:
        require_group(session, updates["group_id"])
    for key, value in updates.items():
        setattr(student, key, value)
    try:
        session.commit()
        session.refresh(student)
    except IntegrityError as error:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Student violates database constraint",
        ) from error
    return student


@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, session: DB) -> Response:
    student = require_student(session, student_id)
    StudentRepository(session).delete(student.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/groups/{group_id}/students", response_model=list[StudentResponse])
def group_students(group_id: int, session: DB) -> list[Student]:
    require_group(session, group_id)
    statement = select(Student).where(Student.group_id == group_id).order_by(Student.id)
    return list(session.scalars(statement))


@app.get("/groups/{group_id}/statistics", response_model=GroupStatistics)
def group_statistics(group_id: int, session: DB) -> GroupStatistics:
    require_group(session, group_id)
    statement = select(func.count(Student.id), func.avg(Student.average_grade)).where(
        Student.group_id == group_id
    )
    count, average = session.execute(statement).one()
    best = session.scalar(
        select(Student)
        .where(Student.group_id == group_id)
        .order_by(Student.average_grade.desc(), Student.id)
        .limit(1)
    )
    return GroupStatistics(
        group_id=group_id,
        students_count=count,
        average_grade=float(average) if average is not None else None,
        best_student=StudentResponse.model_validate(best) if best is not None else None,
    )
