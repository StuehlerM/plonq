"""Tests for where / filtering."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_where_basic() -> None:
    result = Queryable([1, 2, 3, 4, 5]).where(lambda x: x > 3).to_list()
    assert result == [4, 5]


def test_where_no_match() -> None:
    result = Queryable([1, 2, 3]).where(lambda x: x > 10).to_list()
    assert result == []


def test_where_all_match() -> None:
    result = Queryable([1, 2, 3]).where(lambda x: x > 0).to_list()
    assert result == [1, 2, 3]


def test_where_empty_source() -> None:
    result = Queryable([]).where(lambda x: x > 0).to_list()
    assert result == []


def test_where_chained() -> None:
    result = (
        Queryable([1, 2, 3, 4, 5, 6])
        .where(lambda x: x % 2 == 0)
        .where(lambda x: x > 2)
        .to_list()
    )
    assert result == [4, 6]


def test_where_is_lazy() -> None:
    """Generator should not be consumed until terminal call."""
    calls: list[int] = []

    def predicate(x: int) -> bool:
        calls.append(x)
        return x > 2

    q = Queryable([1, 2, 3]).where(predicate)
    assert calls == []  # nothing consumed yet
    q.to_list()
    assert len(calls) == 3


def test_where_objects(people) -> None:  # type: ignore[no-untyped-def]
    adults = Queryable(people).where(lambda p: p.age >= 18).to_list()
    assert all(p.age >= 18 for p in adults)
    assert len(adults) == 3
