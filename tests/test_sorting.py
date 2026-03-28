"""Tests for order_by, order_by_descending, then_by, then_by_descending, reverse."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_order_by_ascending() -> None:
    result = Queryable([3, 1, 4, 1, 5]).order_by(lambda x: x).to_list()
    assert result == [1, 1, 3, 4, 5]


def test_order_by_descending() -> None:
    result = Queryable([3, 1, 4, 1, 5]).order_by_descending(lambda x: x).to_list()
    assert result == [5, 4, 3, 1, 1]


def test_order_by_key(people) -> None:  # type: ignore[no-untyped-def]
    result = Queryable(people).order_by(lambda p: p.name).to_list()
    names = [p.name for p in result]
    assert names == sorted(names)


def test_order_by_descending_key(people) -> None:  # type: ignore[no-untyped-def]
    result = Queryable(people).order_by_descending(lambda p: p.age).to_list()
    ages = [p.age for p in result]
    assert ages == sorted(ages, reverse=True)


def test_then_by() -> None:
    data = [(2, "b"), (1, "z"), (1, "a"), (2, "a")]
    result = (
        Queryable(data)
        .order_by(lambda x: x[0])
        .then_by(lambda x: x[1])
        .to_list()
    )
    assert result == [(1, "a"), (1, "z"), (2, "a"), (2, "b")]


def test_then_by_descending() -> None:
    data = [(2, "b"), (1, "z"), (1, "a"), (2, "a")]
    result = (
        Queryable(data)
        .order_by(lambda x: x[0])
        .then_by_descending(lambda x: x[1])
        .to_list()
    )
    assert result == [(1, "z"), (1, "a"), (2, "b"), (2, "a")]


def test_reverse() -> None:
    result = Queryable([1, 2, 3]).reverse().to_list()
    assert result == [3, 2, 1]


def test_reverse_empty() -> None:
    result = Queryable([]).reverse().to_list()
    assert result == []


def test_order_by_to_tuple() -> None:
    result = Queryable([3, 1, 2]).order_by(lambda x: x).to_tuple()
    assert result == (1, 2, 3)


def test_ordered_len() -> None:
    oq = Queryable([3, 1, 2]).order_by(lambda x: x)
    assert len(oq) == 3
