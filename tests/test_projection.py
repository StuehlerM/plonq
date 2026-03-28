"""Tests for select / select_many projection."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_select_transform() -> None:
    result = Queryable([1, 2, 3]).select(lambda x: x * 2).to_list()
    assert result == [2, 4, 6]


def test_select_type_change() -> None:
    result = Queryable([1, 2, 3]).select(str).to_list()
    assert result == ["1", "2", "3"]


def test_select_empty() -> None:
    result = Queryable([]).select(lambda x: x).to_list()
    assert result == []


def test_select_objects(people) -> None:  # type: ignore[no-untyped-def]
    emails = Queryable(people).select(lambda p: p.email).to_list()
    assert emails == [p.email for p in people]


def test_select_after_where(people) -> None:  # type: ignore[no-untyped-def]
    names = (
        Queryable(people)
        .where(lambda p: p.age >= 18)
        .select(lambda p: p.name)
        .to_list()
    )
    assert "Bob" not in names
    assert "Diana" not in names


def test_select_is_lazy() -> None:
    calls: list[int] = []

    def selector(x: int) -> int:
        calls.append(x)
        return x

    q = Queryable([1, 2, 3]).select(selector)
    assert calls == []
    q.to_list()
    assert calls == [1, 2, 3]


def test_select_many_basic() -> None:
    result = Queryable([[1, 2], [3, 4], [5]]).select_many(lambda x: x).to_list()
    assert result == [1, 2, 3, 4, 5]


def test_select_many_strings() -> None:
    result = Queryable(["abc", "de"]).select_many(list).to_list()
    assert result == ["a", "b", "c", "d", "e"]


def test_select_many_empty_inner() -> None:
    result = Queryable([[1], [], [2]]).select_many(lambda x: x).to_list()
    assert result == [1, 2]


def test_select_many_empty_source() -> None:
    result = Queryable([]).select_many(lambda x: x).to_list()
    assert result == []
