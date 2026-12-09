"""Thread/process and I/O-bound experiments with Windows spawn-safe workers."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from threading import Lock, Thread

from student_manager.analytics import grade_score


def threaded_scores(grades: list[float], workers: int = 4, rounds: int = 32) -> list[float]:
    if workers < 1:
        raise ValueError("workers must be positive")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(grade_score, grades, [rounds] * len(grades)))


def _score_chunk(arguments: tuple[list[float], int]) -> list[float]:
    values, rounds = arguments
    return [grade_score(value, rounds) for value in values]


def process_scores(grades: list[float], workers: int = 4, rounds: int = 32) -> list[float]:
    if workers < 1:
        raise ValueError("workers must be positive")
    if not grades:
        return []
    chunk_size = max(1, (len(grades) + workers * 3 - 1) // (workers * 3))
    chunks = [
        (grades[index:index + chunk_size], rounds)
        for index in range(0, len(grades), chunk_size)
    ]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(_score_chunk, chunks))
    return [value for part in parts for value in part]


def synchronized_increment(workers: int = 4, steps: int = 200) -> int:
    if workers < 1 or steps < 0:
        raise ValueError("workers must be positive and steps nonnegative")
    counter = [0]
    lock = Lock()

    def increment() -> None:
        for _ in range(steps):
            with lock:
                counter[0] += 1

    threads = [Thread(target=increment) for _ in range(workers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return counter[0]


def read_student_file(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig") as stream:
        return max(0, sum(1 for _ in stream) - 1)


def load_files_sequential(paths: list[Path]) -> list[int]:
    return [read_student_file(path) for path in paths]


def load_files_threads(paths: list[Path], workers: int = 4) -> list[int]:
    if workers < 1:
        raise ValueError("workers must be positive")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(read_student_file, paths))
