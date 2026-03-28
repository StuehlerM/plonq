"""Tests for partitioning operations."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_take_basic() -> None:
    assert Queryable([1, 2, 3, 4, 5]).take(3).to_list() == [1, 2, 3]


def test_take_more_than_length() -> None:
    assert Queryable([1, 2]).take(10).to_list() == [1, 2]


def test_take_zero() -> None:
    assert Queryable([1, 2, 3]).take(0).to_list() == []


def test_take_last_basic() -> None:
    assert Queryable([1, 2, 3, 4, 5]).take_last(2).to_list() == [4, 5]


def test_take_last_zero() -> None:
    assert Queryable([1, 2, 3]).take_last(0).to_list() == []


def test_take_last_more_than_length() -> None:
    assert Queryable([1, 2]).take_last(10).to_list() == [1, 2]


def test_take_while() -> None:
    result = Queryable([1, 2, 3, 4, 1]).take_while(lambda x: x < 4).to_list()
    assert result == [1, 2, 3]


def test_take_while_none_match() -> None:
    assert Queryable([5, 6]).take_while(lambda x: x < 3).to_list() == []


def test_skip_basic() -> None:
    assert Queryable([1, 2, 3, 4, 5]).skip(3).to_list() == [4, 5]


def test_skip_more_than_length() -> None:
    assert Queryable([1, 2]).skip(10).to_list() == []


def test_skip_zero() -> None:
    assert Queryable([1, 2, 3]).skip(0).to_list() == [1, 2, 3]


def test_skip_last_basic() -> None:
    assert Queryable([1, 2, 3, 4, 5]).skip_last(2).to_list() == [1, 2, 3]


def test_skip_last_zero() -> None:
    assert Queryable([1, 2, 3]).skip_last(0).to_list() == [1, 2, 3]


def test_skip_while() -> None:
    result = Queryable([1, 2, 3, 4, 1]).skip_while(lambda x: x < 3).to_list()
    assert result == [3, 4, 1]


def test_skip_while_all_skip() -> None:
    assert Queryable([1, 2, 3]).skip_while(lambda x: x < 10).to_list() == []


def test_chunk_basic() -> None:
    result = Queryable([1, 2, 3, 4, 5]).chunk(2).to_list()
    assert result == [[1, 2], [3, 4], [5]]


def test_chunk_exact() -> None:
    result = Queryable([1, 2, 3, 4]).chunk(2).to_list()
    assert result == [[1, 2], [3, 4]]


def test_chunk_larger_than_source() -> None:
    result = Queryable([1, 2]).chunk(10).to_list()
    assert result == [[1, 2]]


def test_chunk_invalid_size() -> None:
    with pytest.raises(ValueError):
        Queryable([1, 2]).chunk(0).to_list()
