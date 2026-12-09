"""Focused checks for the Lab 02 collection and functional-decomposition tasks."""
from student_manager.processing.collections import (
    calculate_average_values,
    count_students_by_group,
    create_grade_filter,
    create_record,
    create_student_index,
    filter_students,
    find_linear,
    get_unique_groups,
    group_students,
    sample_students,
    sort_students,
)


def test_collections_index_and_aggregation() -> None:
    students = sample_students()
    assert get_unique_groups(students) == {"ФЕП-31", "ФЕП-32", "ФЕП-33"}
    assert count_students_by_group(students)["ФЕП-32"] == 2
    assert len(group_students(students)["ФЕП-31"]) == 2
    assert create_student_index(students)[1] == students[0]
    assert find_linear(students, 3) == students[2]


def test_functional_helpers_and_closure() -> None:
    students = sample_students()
    selected = filter_students(students, create_grade_filter(85))
    assert [student.student_id for student in selected] == [1, 2, 3]
    assert sort_students(students, key=lambda item: item.average_grade, reverse=True)[0].student_id == 2
    assert calculate_average_values(80, 90, 100) == 90
    assert create_record(first_name="Марія", group="ФЕП-32")["group"] == "ФЕП-32"
