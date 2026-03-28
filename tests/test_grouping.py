"""Tests for group_by and to_lookup."""
from __future__ import annotations
import pytest
from plonq import Queryable, Grouping, Lookup


def test_group_by_basic() -> None:
    data = [1, 2, 3, 4, 5, 6]
    groups = Queryable(data).group_by(lambda x: x % 2).to_list()
    assert len(groups) == 2
    keys = {g.key for g in groups}
    assert keys == {0, 1}


def test_group_by_key_elements() -> None:
    data = ["a", "bb", "cc", "ddd"]
    groups = {g.key: list(g) for g in Queryable(data).group_by(lambda x: len(x))}
    assert groups[1] == ["a"]
    assert sorted(groups[2]) == ["bb", "cc"]
    assert groups[3] == ["ddd"]


def test_group_by_element_selector() -> None:
    data = [("a", 1), ("b", 2), ("a", 3)]
    groups = {g.key: list(g) for g in Queryable(data).group_by(lambda x: x[0], lambda x: x[1])}
    assert groups["a"] == [1, 3]
    assert groups["b"] == [2]


def test_group_by_result_selector() -> None:
    data = [1, 2, 3, 4]
    result = (
        Queryable(data)
        .group_by(lambda x: x % 2, result_selector=lambda key, g: (key, len(g)))
        .to_list()
    )
    result_dict = dict(result)  # type: ignore[arg-type]
    assert result_dict[0] == 2
    assert result_dict[1] == 2


def test_group_by_iterable_grouping() -> None:
    groups = list(Queryable([1, 2, 3]).group_by(lambda x: x > 1))
    for g in groups:
        assert isinstance(g, Grouping)


def test_to_lookup_basic() -> None:
    data = [("a", 1), ("b", 2), ("a", 3)]
    lookup = Queryable(data).to_lookup(lambda x: x[0])
    assert lookup["a"] == [("a", 1), ("a", 3)]
    assert lookup["b"] == [("b", 2)]


def test_to_lookup_missing_key() -> None:
    lookup = Queryable([("a", 1)]).to_lookup(lambda x: x[0])
    assert lookup["z"] == []


def test_to_lookup_contains() -> None:
    lookup = Queryable([1, 2, 3]).to_lookup(lambda x: x % 2)
    assert 0 in lookup
    assert 1 in lookup
    assert 2 not in lookup


def test_to_lookup_len() -> None:
    lookup = Queryable([1, 2, 3, 4]).to_lookup(lambda x: x % 2)
    assert len(lookup) == 2


def test_to_lookup_with_element_selector() -> None:
    data = [("a", 1), ("a", 2), ("b", 3)]
    lookup = Queryable(data).to_lookup(lambda x: x[0], lambda x: x[1])
    assert lookup["a"] == [1, 2]
    assert lookup["b"] == [3]
