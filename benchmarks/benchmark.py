"""Run the Lab 09 performance comparison and save machine-readable results."""

from __future__ import annotations

import argparse
import json
import platform
import statistics
from pathlib import Path
from typing import Callable, TypeVar

from student_manager.analytics import (
    generate_students,
    sequential_scores,
    statistics_numpy,
    statistics_python,
)
from student_manager.performance.cache import CachedStudentRegistry
from student_manager.performance.parallel import (
    load_files_sequential,
    load_files_threads,
    process_scores,
    synchronized_increment,
    threaded_scores,
)
from student_manager.performance.profiling import (
    benchmark_timeit,
    peak_memory,
    profile_function,
)
from student_manager.processing.pipeline import build_pipeline, read_eager

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "evidence" / "lab09" / "combined_benchmark_results.json"
T = TypeVar("T")


def timed_repeated(function: Callable[[], T], repeats: int) -> tuple[T, float]:
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    durations = benchmark_timeit(function, repeats)
    result = function()
    return result, statistics.median(durations)


def run_benchmarks(
    sizes: tuple[int, ...] = (10_000, 100_000, 150_000),
    repeats: int = 3,
    workers: tuple[int, ...] = (1, 2, 4),
) -> dict[str, object]:
    results: dict[str, object] = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "repeats": repeats,
        "measurements": [],
    }
    measurements: list[dict[str, object]] = []
    for size in sizes:
        students = generate_students(size, seed=42)
        grades = [student.average_grade for student in students]
        baseline, baseline_seconds = timed_repeated(lambda: statistics_python(grades), repeats)
        numpy_result, numpy_seconds = timed_repeated(lambda: statistics_numpy(grades), repeats)
        if any(abs(baseline[key] - numpy_result[key]) > 1e-9 for key in baseline):
            raise AssertionError("NumPy result differs from Python baseline")

        row: dict[str, object] = {
            "records": size,
            "python_seconds": baseline_seconds,
            "numpy_seconds": numpy_seconds,
            "numpy_speedup": baseline_seconds / numpy_seconds,
            "group_count": len({student.group for student in students}),
        }
        sample = grades[: min(2_000, size)]
        executor_results: dict[str, object] = {}
        for worker_count in workers:
            thread_result, thread_seconds = timed_repeated(
                lambda: threaded_scores(sample, workers=worker_count, rounds=12), repeats
            )
            process_result, process_seconds = timed_repeated(
                lambda: process_scores(sample, workers=worker_count, rounds=12), repeats
            )
            sequential_result, sequential_seconds = timed_repeated(
                lambda: sequential_scores(sample, rounds=12), repeats
            )
            if thread_result != sequential_result or process_result != sequential_result:
                raise AssertionError("Executor result differs from sequential baseline")
            executor_results[str(worker_count)] = {
                "sequential_seconds": sequential_seconds,
                "thread_seconds": thread_seconds,
                "process_seconds": process_seconds,
            }
        row["executors"] = executor_results
        measurements.append(row)
    results["measurements"] = measurements

    cache_registry = CachedStudentRegistry(generate_students(10_000))
    cache_first, cache_first_seconds = timed_repeated(
        lambda: cache_registry.group_statistics("ФЕП-32"), repeats
    )
    cache_second, cache_second_seconds = timed_repeated(
        lambda: cache_registry.group_statistics("ФЕП-32"), repeats
    )
    if cache_first != cache_second:
        raise AssertionError("Cached result differs from the initial group statistics")
    cache_registry.change_grade(2, 99.0)
    cache_after_update, cache_update_seconds = timed_repeated(
        lambda: cache_registry.group_statistics("ФЕП-32"), repeats
    )
    results["cache"] = {
        "first_seconds": cache_first_seconds,
        "cached_seconds": cache_second_seconds,
        "after_invalidation_seconds": cache_update_seconds,
        "changed": cache_first != cache_after_update,
        "cache_info": str(cache_registry.cache_info()),
    }
    results["lock_counter"] = synchronized_increment(workers=4, steps=1_000)
    sample_paths = [ROOT / "data" / "sample.csv", ROOT / "data" / "import_students.csv"]
    results["io"] = {
        "sequential": load_files_sequential(sample_paths),
        "threads": load_files_threads(sample_paths, workers=2),
    }
    _, peak = peak_memory(lambda: generate_students(10_000))
    results["peak_python_bytes"] = peak
    csv_path = ROOT / "data" / "students.csv"
    _, lazy_peak = peak_memory(lambda: sum(1 for _ in build_pipeline(csv_path)))
    _, eager_peak = peak_memory(lambda: read_eager(csv_path))
    results["streaming_memory"] = {
        "lazy_peak_bytes": lazy_peak,
        "eager_peak_bytes": eager_peak,
        "lazy_to_eager_ratio": lazy_peak / eager_peak if eager_peak else None,
    }
    results["profile"] = profile_function(
        lambda: statistics_python([student.average_grade for student in students]),
        lines=10,
    )
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--small", action="store_true", help="Short smoke run")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    sizes = (1_000, 10_000, 100_000) if args.small else (10_000, 100_000, 150_000)
    results = run_benchmarks(sizes=sizes, repeats=args.repeats)
    for row in results["measurements"]:
        print(
            f"{row['records']:>8} records | Python={row['python_seconds']:.6f}s | "
            f"NumPy={row['numpy_seconds']:.6f}s | speedup={row['numpy_speedup']:.2f}x"
        )
    print(f"Результати збережено: {RESULTS}")


if __name__ == "__main__":
    main()
