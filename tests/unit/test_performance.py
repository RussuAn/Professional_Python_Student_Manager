from pathlib import Path

import pytest

from student_manager.analytics import generate_students, grade_score, statistics_numpy, statistics_python
from student_manager.performance.cache import CachedStudentRegistry
from student_manager.performance.parallel import (
    load_files_sequential,
    load_files_threads,
    process_scores,
    synchronized_increment,
    threaded_scores,
)
from student_manager.performance.profiling import benchmark_repeated, peak_memory, profile_function, speedup


def test_cache_hit_and_invalidation_after_add_and_update() -> None:
    students = generate_students(100, seed=1)
    registry = CachedStudentRegistry(students)
    first = registry.group_statistics("ФЕП-32")
    second = registry.group_statistics("феп-32")
    assert first == second
    assert registry.cache_info().hits >= 1
    from student_manager.processing.records import StudentRecord
    registry.add_student(StudentRecord(101, "Ірина", "Новак", "ФЕП-32", 88.0))
    registry.change_grade(2, 100)
    assert registry.group_statistics("ФЕП-32") != first


def test_cache_rejects_duplicate_and_missing_student() -> None:
    students = generate_students(2)
    registry = CachedStudentRegistry(students)
    with pytest.raises(ValueError, match="Duplicate"):
        registry.add_student(students[0])
    with pytest.raises(ValueError, match="not found"):
        registry.change_grade(999, 80)


def test_thread_process_and_lock_results() -> None:
    values = [10.0, 20.0, 30.0, 40.0]
    sequential = [grade_score(v, 8) for v in values]
    assert threaded_scores(values, workers=2, rounds=8) == sequential
    assert process_scores(values, workers=2, rounds=8) == sequential
    assert synchronized_increment(workers=4, steps=100) == 400


def test_parallel_file_loading(tmp_path: Path) -> None:
    paths = []
    for index in range(3):
        path = tmp_path / f"students_{index}.csv"
        path.write_text("student_id,first_name\n1,Марія\n2,Олена\n", encoding="utf-8")
        paths.append(path)
    assert load_files_sequential(paths) == [2, 2, 2]
    assert load_files_threads(paths, workers=2) == [2, 2, 2]


def test_profiling_helpers() -> None:
    samples = benchmark_repeated(lambda: sum(range(10)), repeats=3)
    assert len(samples) == 3
    assert all(value >= 0 for value in samples)
    assert speedup(2.0, 1.0) == 2.0
    with pytest.raises(ValueError):
        speedup(0, 1)
    result, peak = peak_memory(lambda: [0] * 100)
    assert len(result) == 100
    assert peak > 0
    assert "function calls" in profile_function(lambda: sum(range(10)))


def test_statistics_reject_empty_and_match_numpy() -> None:
    grades = [10.0, 20.0, 30.0, 40.0]
    baseline = statistics_python(grades)
    optimized = statistics_numpy(grades)
    for key in baseline:
        assert optimized[key] == pytest.approx(baseline[key])
    with pytest.raises(ValueError):
        statistics_numpy([])


def test_parallel_input_validation_and_empty_process() -> None:
    assert process_scores([], workers=2) == []
    with pytest.raises(ValueError):
        threaded_scores([1.0], workers=0)
    with pytest.raises(ValueError):
        process_scores([1.0], workers=0)
    with pytest.raises(ValueError):
        load_files_threads([], workers=0)
    with pytest.raises(ValueError):
        benchmark_repeated(lambda: None, repeats=0)


def test_timeit_benchmark_uses_repeated_measurements() -> None:
    from student_manager.performance.profiling import benchmark_timeit

    samples = benchmark_timeit(lambda: sum(range(20)), repeats=3)
    assert len(samples) == 3
    assert all(value >= 0 for value in samples)
