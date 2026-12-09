from itertools import islice

import pytest

from student_manager.processing.collections import sample_students
from student_manager.processing.iterators import BatchIterator, batched_students, infinite_ids


def test_batch_iterator_yields_final_partial_batch() -> None:
    students = sample_students()
    assert [len(batch) for batch in BatchIterator(students, 4)] == [4, 2]
    assert list(batched_students(students[:1], 2)) == [[students[0]]]


def test_batch_iterator_rejects_nonpositive_size() -> None:
    with pytest.raises(ValueError):
        BatchIterator(sample_students(), 0)


def test_infinite_id_generator_is_lazy() -> None:
    assert list(islice(infinite_ids(), 5)) == [1, 2, 3, 4, 5]
