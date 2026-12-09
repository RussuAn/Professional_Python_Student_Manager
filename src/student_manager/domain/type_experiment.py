"""Run mypy against a deliberately incorrect snippet, then its corrected version."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

BROKEN = """from student_manager.domain.entities import StudentEntity
from student_manager.domain.repositories import InMemoryRepository
from student_manager.domain.value_objects import GroupValue

student_id: int = "1"

def average() -> float:
    return "95.0"

repository = InMemoryRepository[StudentEntity]()
repository.add(GroupValue(1, "ФЕП-32"))
"""

FIXED = """from student_manager.domain.entities import StudentEntity
from student_manager.domain.repositories import InMemoryRepository
from student_manager.domain.value_objects import GroupValue

student_id: int = 1

def average() -> float:
    return 95.0

repository = InMemoryRepository[StudentEntity]()
repository.add(StudentEntity(student_id, "Марія", "Дорош", GroupValue(1, "ФЕП-32")))
"""


def check(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", "--no-incremental", str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "type_demo.py"
        path.write_text(BROKEN, encoding="utf-8")
        broken = check(path)
        print("ДО ВИПРАВЛЕННЯ")
        print(broken.stdout)
        if broken.returncode != 1 or broken.stdout.count("error:") != 3:
            raise RuntimeError(broken.stderr or "Очікувалися три помилки mypy")
        path.write_text(FIXED, encoding="utf-8")
        fixed = check(path)
        print("ПІСЛЯ ВИПРАВЛЕННЯ")
        print(fixed.stdout)
        if fixed.returncode != 0:
            raise RuntimeError(fixed.stderr or fixed.stdout)


if __name__ == "__main__":
    main()
