"""Repeatable timing, cProfile output and peak Python-allocation measurement."""

from __future__ import annotations

import cProfile
import io
import pstats
import statistics
import time
import timeit
import tracemalloc
from collections.abc import Callable
from typing import Any


def benchmark_repeated(function: Callable[[], Any], repeats: int = 5) -> list[float]:
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    measurements: list[float] = []
    for _ in range(repeats):
        started = time.perf_counter()
        function()
        measurements.append(time.perf_counter() - started)
    return measurements


def benchmark_timeit(function: Callable[[], Any], repeats: int = 5) -> list[float]:
    """Measure one call per repeat with the standard-library timeit module."""
    if repeats < 1:
        raise ValueError("repeats must be at least 1")
    return timeit.repeat(function, repeat=repeats, number=1)


def speedup(baseline: float, optimized: float) -> float:
    if baseline <= 0 or optimized <= 0:
        raise ValueError("Times must be positive")
    return baseline / optimized


def profile_function(function: Callable[[], Any], lines: int = 18) -> str:
    profiler = cProfile.Profile()
    profiler.enable()
    function()
    profiler.disable()
    output = io.StringIO()
    pstats.Stats(profiler, stream=output).sort_stats("cumulative").print_stats(lines)
    return output.getvalue()


def peak_memory(function: Callable[[], Any]) -> tuple[Any, int]:
    tracemalloc.start()
    try:
        result = function()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, peak


def median_time(function: Callable[[], Any], repeats: int = 5) -> float:
    return statistics.median(benchmark_repeated(function, repeats))
