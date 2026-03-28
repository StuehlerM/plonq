from __future__ import annotations

from typing import Generic, Iterator, TypeVar

TKey = TypeVar("TKey")
TElement = TypeVar("TElement")


class Lookup(Generic[TKey, TElement]):
    """An immutable multi-map: each key maps to a list of elements."""

    def __init__(self, data: dict[TKey, list[TElement]]) -> None:
        self._data = data

    def __getitem__(self, key: TKey) -> list[TElement]:
        return self._data.get(key, [])

    def __contains__(self, key: object) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self) -> Iterator[TKey]:
        return iter(self._data)

    def keys(self) -> list[TKey]:
        return list(self._data.keys())

    def __repr__(self) -> str:
        return f"Lookup({self._data!r})"
