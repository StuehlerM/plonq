"""Tests for static generation methods."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_range_basic() -> None:
    assert Queryable.range(0, 5).to_list() == [0, 1, 2, 3, 4]


def test_range_offset() -> None:
    assert Queryable.range(3, 4).to_list() == [3, 4, 5, 6]


def test_range_zero_count() -> None:
    assert Queryable.range(0, 0).to_list() == []


def test_repeat_basic() -> None:
    assert Queryable.repeat("x", 3).to_list() == ["x", "x", "x"]


def test_repeat_zero() -> None:
    assert Queryable.repeat(1, 0).to_list() == []


def test_empty_basic() -> None:
    assert Queryable.empty().to_list() == []


def test_empty_iterable() -> None:
    assert list(Queryable.empty()) == []


def test_range_chained() -> None:
    result = Queryable.range(1, 10).where(lambda x: x % 3 == 0).to_list()
    assert result == [3, 6, 9]


def test_repeat_chained() -> None:
    result = Queryable.repeat(2, 5).select(lambda x: x * 3).to_list()
    assert result == [6, 6, 6, 6, 6]
