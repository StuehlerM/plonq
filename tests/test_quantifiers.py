"""Tests for quantifiers: any, all, contains, sequence_equal."""
from __future__ import annotations
import pytest
from plonq import Queryable


def test_any_non_empty_no_predicate() -> None:
    assert Queryable([1, 2, 3]).any() is True


def test_any_empty_no_predicate() -> None:
    assert Queryable([]).any() is False


def test_any_with_predicate_match() -> None:
    assert Queryable([1, 2, 3]).any(lambda x: x > 2) is True


def test_any_with_predicate_no_match() -> None:
    assert Queryable([1, 2, 3]).any(lambda x: x > 10) is False


def test_all_true() -> None:
    assert Queryable([2, 4, 6]).all(lambda x: x % 2 == 0) is True


def test_all_false() -> None:
    assert Queryable([2, 3, 6]).all(lambda x: x % 2 == 0) is False


def test_all_empty() -> None:
    assert Queryable([]).all(lambda x: x > 0) is True


def test_contains_found() -> None:
    assert Queryable([1, 2, 3]).contains(2) is True


def test_contains_not_found() -> None:
    assert Queryable([1, 2, 3]).contains(99) is False


def test_contains_empty() -> None:
    assert Queryable([]).contains(1) is False


def test_sequence_equal_true() -> None:
    assert Queryable([1, 2, 3]).sequence_equal([1, 2, 3]) is True


def test_sequence_equal_false_value() -> None:
    assert Queryable([1, 2, 3]).sequence_equal([1, 2, 4]) is False


def test_sequence_equal_false_length() -> None:
    assert Queryable([1, 2]).sequence_equal([1, 2, 3]) is False


def test_sequence_equal_empty() -> None:
    assert Queryable([]).sequence_equal([]) is True
