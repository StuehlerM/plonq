"""Tests for zip, cast, of_type."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_zip_basic() -> None:
    result = Queryable([1, 2, 3]).zip([4, 5, 6]).to_list()
    assert result == [(1, 4), (2, 5), (3, 6)]


def test_zip_unequal_length() -> None:
    result = Queryable([1, 2, 3]).zip([4, 5]).to_list()
    assert result == [(1, 4), (2, 5)]


def test_zip_with_result_selector() -> None:
    result = Queryable([1, 2, 3]).zip([4, 5, 6], lambda a, b: a + b).to_list()
    assert result == [5, 7, 9]


def test_cast_valid() -> None:
    result = Queryable([1, 2, 3]).cast(int).to_list()
    assert result == [1, 2, 3]


def test_cast_invalid_raises() -> None:
    with pytest.raises(TypeError):
        Queryable([1, "two", 3]).cast(int).to_list()


def test_of_type_basic() -> None:
    result = Queryable([1, "a", 2, "b", 3]).of_type(int).to_list()
    assert result == [1, 2, 3]


def test_of_type_strings() -> None:
    result = Queryable([1, "a", 2.0, "b"]).of_type(str).to_list()
    assert result == ["a", "b"]


def test_of_type_empty_result() -> None:
    result = Queryable([1, 2, 3]).of_type(str).to_list()
    assert result == []
