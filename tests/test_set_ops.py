"""Tests for set operations."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_distinct() -> None:
    result = Queryable([1, 2, 2, 3, 1]).distinct().to_list()
    assert result == [1, 2, 3]


def test_distinct_empty() -> None:
    assert Queryable([]).distinct().to_list() == []


def test_distinct_by() -> None:
    data = [("a", 1), ("b", 2), ("a", 3)]
    result = Queryable(data).distinct_by(lambda x: x[0]).to_list()
    assert result == [("a", 1), ("b", 2)]


def test_union() -> None:
    result = Queryable([1, 2, 3]).union([2, 3, 4]).to_list()
    assert sorted(result) == [1, 2, 3, 4]


def test_union_no_dupes() -> None:
    result = Queryable([1, 1]).union([1]).to_list()
    assert result == [1]


def test_union_by() -> None:
    a = [("a", 1), ("b", 2)]
    b = [("a", 99), ("c", 3)]
    result = Queryable(a).union_by(b, lambda x: x[0]).to_list()
    keys = [r[0] for r in result]
    assert sorted(keys) == ["a", "b", "c"]


def test_intersect() -> None:
    result = Queryable([1, 2, 3, 2]).intersect([2, 3, 4]).to_list()
    assert result == [2, 3]


def test_intersect_empty() -> None:
    assert Queryable([1, 2]).intersect([3, 4]).to_list() == []


def test_intersect_by() -> None:
    a = [("a", 1), ("b", 2)]
    b = ["a", "c"]
    result = Queryable(a).intersect_by(b, lambda x: x[0]).to_list()
    assert result == [("a", 1)]


def test_except_for() -> None:
    result = Queryable([1, 2, 3, 2]).except_for([2]).to_list()
    assert result == [1, 3]


def test_except_for_empty_other() -> None:
    result = Queryable([1, 2, 3]).except_for([]).to_list()
    assert result == [1, 2, 3]


def test_except_for_by() -> None:
    a = [("a", 1), ("b", 2), ("a", 3)]
    result = Queryable(a).except_for_by(["a"], lambda x: x[0]).to_list()
    assert result == [("b", 2)]
