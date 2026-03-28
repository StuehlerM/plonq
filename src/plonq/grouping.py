from __future__ import annotations

from typing import Generic, Iterator, TypeVar

TKey = TypeVar("TKey")
TElement = TypeVar("TElement")


class Grouping(Generic[TKey, TElement]):
    """A group of elements sharing a common key."""

    def __init__(self, key: TKey, elements: list[TElement]) -> None:
        self._key = key
        self._elements = elements

    @property
    def key(self) -> TKey:
        return self._key

    def __iter__(self) -> Iterator[TElement]:
        return iter(self._elements)

    def __len__(self) -> int:
        return len(self._elements)

    def __repr__(self) -> str:
        return f"Grouping(key={self._key!r}, elements={self._elements!r})"
