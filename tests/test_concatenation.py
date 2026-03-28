"""Tests for concat, append, prepend."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_concat_basic() -> None:
    result = Queryable([1, 2]).concat([3, 4]).to_list()
    assert result == [1, 2, 3, 4]


def test_concat_empty_right() -> None:
    assert Queryable([1, 2]).concat([]).to_list() == [1, 2]


def test_concat_empty_left() -> None:
    assert Queryable([]).concat([1, 2]).to_list() == [1, 2]


def test_append_basic() -> None:
    assert Queryable([1, 2]).append(3).to_list() == [1, 2, 3]


def test_append_empty() -> None:
    assert Queryable([]).append(1).to_list() == [1]


def test_prepend_basic() -> None:
    assert Queryable([2, 3]).prepend(1).to_list() == [1, 2, 3]


def test_prepend_empty() -> None:
    assert Queryable([]).prepend(1).to_list() == [1]
