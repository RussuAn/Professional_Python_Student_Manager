from collections import Counter
from itertools import islice
from pathlib import Path

import pytest

from student_manager.analytics import (
    best_student,
    find_by_group,
    generate_students,
    group_statistics,
    rating,
    statistics_numpy,
    statistics_python,
)
from student_manager.import_export.models import ImportStatistics
from student_manager.processing.collections import (
    calculate_average,
    calculate_average_values,
    count_students_by_group,
    create_grade_filter,
    create_record,
    create_student_index,
    filter_students,
    find_best_student,
    find_linear,
    get_unique_groups,
    group_students,
    sample_students,
    sort_students,
)
from student_manager.processing.iterators import BatchIterator, batched_students, infinite_ids
from student_manager.processing.pipeline import build_pipeline, read_eager, search_records, top_students
from student_manager.processing.records import StudentRecord


def test_lab2_collections_and_aggregations() -> None:
    students = sample_students()
    assert len(get_unique_groups(students)) == 3
    assert count_students_by_group(students) == Counter({"ФЕП-32": 2, "ФЕП-31": 2, "ФЕП-33": 2})
    assert calculate_average(students) == pytest.approx(84.6666667)
    assert find_best_student(students).student_id == 2
    assert group_students(students)["ФЕП-32"][0].last_name == "Дорош"


def test_lab2_index_filter_sort_closure_and_kwargs() -> None:
    students = sample_students()
    index = create_student_index(students)
    assert index[3].last_name == "Климчук"
    assert find_linear(students, 2) == index[2]
    assert filter_students(students, create_grade_filter(85)) == [students[0], students[1], students[2]]
    assert sort_students(students, key=lambda student: student.last_name)[0].last_name == "Дорош"
    assert calculate_average_values(80, 90, 100) == pytest.approx(90)
    assert calculate_average_values() is None
    assert create_record(first_name="Марія", group="ФЕП-32")["group"] == "ФЕП-32"


def test_duplicate_index_rejected() -> None:
    student = StudentRecord(1, "Марія", "Дорош", "ФЕП-32", 90)
    with pytest.raises(ValueError, match="унікальними"):
        create_student_index([student, student])


def test_lazy_pipeline_and_eager_equivalence() -> None:
    path = Path(__file__).parents[2] / "data" / "sample.csv"
    lazy_counts = ImportStatistics()
    lazy = list(build_pipeline(path, minimum_grade=80, group="феп-32", counts=lazy_counts))
    eager_counts = ImportStatistics()
    eager = read_eager(path, minimum_grade=80, group="ФЕП-32", counts=eager_counts)
    assert lazy == eager
    assert (lazy_counts.total, lazy_counts.valid, lazy_counts.invalid) == (10, 6, 4)
    assert [student.student_id for student in lazy] == [1, 3]


def test_streaming_pipeline_search_top_and_batches() -> None:
    path = Path(__file__).parents[2] / "data" / "students.csv"
    counts = ImportStatistics()
    pipeline = build_pipeline(path, counts=counts)
    first = next(pipeline)
    assert first.student_id == 1
    # The reader remains lazy: only one record was consumed at this point.
    assert counts.total == 1
    rest = list(pipeline)
    assert counts.total == 100_000
    all_records = [first, *rest]
    assert list(search_records(all_records, student_id=1)) == [first]
    assert top_students(all_records, 3)[0].average_grade >= top_students(all_records, 3)[-1].average_grade
    batches = list(batched_students(all_records[:5], 2))
    assert [len(batch) for batch in batches] == [2, 2, 1]


def test_batch_iterator_validation_and_exhaustion() -> None:
    students = sample_students()
    iterator = BatchIterator(students, 4)
    assert next(iterator) == students[:4]
    assert next(iterator) == students[4:]
    with pytest.raises(StopIteration):
        next(iterator)
    with pytest.raises(ValueError):
        BatchIterator(students, 0)
    assert list(islice(infinite_ids(), 4)) == [1, 2, 3, 4]


def test_lab9_statistics_and_numpy_equivalence() -> None:
    students = generate_students(2_000, seed=10)
    grades = [student.average_grade for student in students]
    python_result = statistics_python(grades)
    numpy_result = statistics_numpy(grades)
    for key in python_result:
        assert numpy_result[key] == pytest.approx(python_result[key], rel=1e-10)
    assert len(find_by_group(students, "ФЕП-32")) > 0
    assert group_statistics(students)["ФЕП-32"]["average"] > 0
    assert best_student(students) is not None
    assert len(rating(students, 10)) == 10
    with pytest.raises(ValueError):
        statistics_python([])
    with pytest.raises(ValueError):
        rating(students, -1)
