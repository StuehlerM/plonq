"""Tests for join and group_join."""
from __future__ import annotations
import pytest
from dataclasses import dataclass
from plonq import Queryable


@dataclass
class Order:
    customer_id: int
    product: str


@dataclass
class Customer:
    id: int
    name: str


def test_join_basic() -> None:
    customers = [Customer(1, "Alice"), Customer(2, "Bob"), Customer(3, "Charlie")]
    orders = [Order(1, "Book"), Order(2, "Pen"), Order(1, "Bag")]
    result = (
        Queryable(customers)
        .join(
            orders,
            outer_key=lambda c: c.id,
            inner_key=lambda o: o.customer_id,
            result_selector=lambda c, o: (c.name, o.product),
        )
        .to_list()
    )
    assert ("Alice", "Book") in result
    assert ("Alice", "Bag") in result
    assert ("Bob", "Pen") in result
    assert len(result) == 3


def test_join_no_match() -> None:
    customers = [Customer(1, "Alice")]
    orders = [Order(99, "Phantom")]
    result = (
        Queryable(customers)
        .join(orders, lambda c: c.id, lambda o: o.customer_id, lambda c, o: (c.name, o.product))
        .to_list()
    )
    assert result == []


def test_group_join_basic() -> None:
    customers = [Customer(1, "Alice"), Customer(2, "Bob")]
    orders = [Order(1, "Book"), Order(1, "Bag"), Order(2, "Pen")]
    result = (
        Queryable(customers)
        .group_join(
            orders,
            outer_key=lambda c: c.id,
            inner_key=lambda o: o.customer_id,
            result_selector=lambda c, os: (c.name, [o.product for o in os]),
        )
        .to_list()
    )
    assert ("Alice", ["Book", "Bag"]) in result
    assert ("Bob", ["Pen"]) in result


def test_group_join_no_match() -> None:
    customers = [Customer(1, "Alice")]
    orders: list[Order] = []
    result = (
        Queryable(customers)
        .group_join(orders, lambda c: c.id, lambda o: o.customer_id, lambda c, os: (c.name, os))
        .to_list()
    )
    assert result == [("Alice", [])]
