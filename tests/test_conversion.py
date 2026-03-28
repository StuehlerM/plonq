"""Tests for conversion terminal operations."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_to_list() -> None:
    assert Queryable([1, 2, 3]).to_list() == [1, 2, 3]


def test_to_tuple() -> None:
    assert Queryable([1, 2, 3]).to_tuple() == (1, 2, 3)


def test_to_set() -> None:
    assert Queryable([1, 2, 2, 3]).to_set() == {1, 2, 3}


def test_to_dictionary_key_only() -> None:
    result = Queryable(["a", "bb", "ccc"]).to_dictionary(lambda x: len(x))
    assert result[1] == "a"
    assert result[2] == "bb"
    assert result[3] == "ccc"


def test_to_dictionary_with_element_selector() -> None:
    result = Queryable(["a", "bb"]).to_dictionary(lambda x: x, lambda x: len(x))
    assert result["a"] == 1
    assert result["bb"] == 2


def test_iter_protocol() -> None:
    result = list(Queryable([1, 2, 3]))
    assert result == [1, 2, 3]


def test_len_protocol() -> None:
    assert len(Queryable([1, 2, 3])) == 3


def test_len_empty() -> None:
    assert len(Queryable([])) == 0
