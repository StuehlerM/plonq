"""Shared fixtures for plonq tests."""
from __future__ import annotations
import pytest
from dataclasses import dataclass


@dataclass
class Person:
    name: str
    age: int
    email: str


@pytest.fixture
def people() -> list[Person]:
    return [
        Person("Alice", 30, "alice@example.com"),
        Person("Bob", 17, "bob@example.com"),
        Person("Charlie", 25, "charlie@example.com"),
        Person("Diana", 17, "diana@example.com"),
        Person("Eve", 22, "eve@example.com"),
    ]
