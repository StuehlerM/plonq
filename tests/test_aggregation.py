"""Tests for aggregation operations."""
from __future__ import annotations
import pytest
from plonq import Queryable
from plonq.exceptions import NoElementError


def test_count_basic() -> None:
    assert Queryable([1, 2, 3]).count() == 3


def test_count_empty() -> None:
    assert Queryable([]).count() == 0


def test_count_with_predicate() -> None:
    assert Queryable([1, 2, 3, 4]).count(lambda x: x % 2 == 0) == 2


def test_sum_basic() -> None:
    assert Queryable([1, 2, 3]).sum() == 6


def test_sum_with_selector() -> None:
    assert Queryable([1, 2, 3]).sum(lambda x: x * 2) == 12


def test_sum_empty() -> None:
    assert Queryable([]).sum() == 0


def test_min_basic() -> None:
    assert Queryable([3, 1, 2]).min() == 1


def test_min_with_selector(people) -> None:  # type: ignore[no-untyped-def]
    assert Queryable(people).min(lambda p: p.age) == 17


def test_max_basic() -> None:
    assert Queryable([3, 1, 2]).max() == 3


def test_max_with_selector(people) -> None:  # type: ignore[no-untyped-def]
    assert Queryable(people).max(lambda p: p.age) == 30


def test_average_basic() -> None:
    assert Queryable([1, 2, 3]).average() == 2.0


def test_average_with_selector() -> None:
    assert Queryable([1, 2, 3]).average(lambda x: float(x)) == 2.0


def test_average_empty_raises() -> None:
    with pytest.raises(NoElementError):
        Queryable([]).average()


def test_aggregate_sum() -> None:
    result = Queryable([1, 2, 3, 4]).aggregate(0, lambda acc, x: acc + x)
    assert result == 10


def test_aggregate_with_result_selector() -> None:
    result = Queryable([1, 2, 3]).aggregate(0, lambda acc, x: acc + x, lambda r: r * 2)
    assert result == 12


def test_aggregate_string_concat() -> None:
    result = Queryable(["a", "b", "c"]).aggregate("", lambda acc, x: acc + x)
    assert result == "abc"
