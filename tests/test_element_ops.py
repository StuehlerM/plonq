"""Tests for element operations."""
from __future__ import annotations
import pytest
from plonq import Queryable
from plonq.exceptions import NoElementError, MoreThanOneElementError


def test_first_basic() -> None:
    assert Queryable([1, 2, 3]).first() == 1


def test_first_with_predicate() -> None:
    assert Queryable([1, 2, 3, 4]).first(lambda x: x > 2) == 3


def test_first_empty_raises() -> None:
    with pytest.raises(NoElementError):
        Queryable([]).first()


def test_first_no_match_raises() -> None:
    with pytest.raises(NoElementError):
        Queryable([1, 2]).first(lambda x: x > 10)


def test_first_or_default_found() -> None:
    assert Queryable([1, 2, 3]).first_or_default() == 1


def test_first_or_default_empty() -> None:
    assert Queryable([]).first_or_default(default=99) == 99


def test_first_or_default_predicate_miss() -> None:
    assert Queryable([1, 2]).first_or_default(default=0, predicate=lambda x: x > 10) == 0


def test_last_basic() -> None:
    assert Queryable([1, 2, 3]).last() == 3


def test_last_with_predicate() -> None:
    assert Queryable([1, 2, 3, 4]).last(lambda x: x < 3) == 2


def test_last_empty_raises() -> None:
    with pytest.raises(NoElementError):
        Queryable([]).last()


def test_last_or_default_empty() -> None:
    assert Queryable([]).last_or_default(default=42) == 42


def test_single_basic() -> None:
    assert Queryable([42]).single() == 42


def test_single_with_predicate() -> None:
    assert Queryable([1, 2, 3]).single(lambda x: x == 2) == 2


def test_single_empty_raises() -> None:
    with pytest.raises(NoElementError):
        Queryable([]).single()


def test_single_multiple_raises() -> None:
    with pytest.raises(MoreThanOneElementError):
        Queryable([1, 2]).single()


def test_single_or_default_empty() -> None:
    assert Queryable([]).single_or_default(default=7) == 7


def test_single_or_default_multiple_raises() -> None:
    with pytest.raises(MoreThanOneElementError):
        Queryable([1, 2]).single_or_default()


def test_element_at_basic() -> None:
    assert Queryable([10, 20, 30]).element_at(1) == 20


def test_element_at_out_of_range() -> None:
    with pytest.raises(IndexError):
        Queryable([1, 2]).element_at(5)


def test_element_at_or_default_found() -> None:
    assert Queryable([10, 20]).element_at_or_default(0) == 10


def test_element_at_or_default_miss() -> None:
    assert Queryable([1]).element_at_or_default(5, default=-1) == -1


def test_default_if_empty_non_empty() -> None:
    result = Queryable([1, 2]).default_if_empty(99).to_list()
    assert result == [1, 2]


def test_default_if_empty_empty() -> None:
    result = Queryable([]).default_if_empty(99).to_list()
    assert result == [99]


def test_default_if_empty_default_none() -> None:
    result = Queryable([]).default_if_empty().to_list()
    assert result == [None]
