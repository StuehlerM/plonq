from __future__ import annotations

import functools
from typing import Callable, Generic, Iterable, Iterator, TypeVar

T = TypeVar("T")
TKey = TypeVar("TKey")


class OrderedQueryable(Generic[T]):
    """An ordered sequence that supports secondary sort keys via then_by."""

    def __init__(
        self,
        source: Iterable[T],
        key_funcs: list[tuple[Callable[[T], object], bool]],
    ) -> None:
        self._source = source
        self._key_funcs = key_funcs

    def _sorted(self) -> list[T]:
        data = list(self._source)
        for key_fn, reverse in reversed(self._key_funcs):
            data.sort(key=key_fn, reverse=reverse)  # type: ignore[arg-type]
        return data

    def then_by(self, key_selector: Callable[[T], object]) -> OrderedQueryable[T]:
        """Add a secondary ascending sort key."""
        return OrderedQueryable(self._source, [*self._key_funcs, (key_selector, False)])

    def then_by_descending(self, key_selector: Callable[[T], object]) -> OrderedQueryable[T]:
        """Add a secondary descending sort key."""
        return OrderedQueryable(self._source, [*self._key_funcs, (key_selector, True)])

    def __iter__(self) -> Iterator[T]:
        return iter(self._sorted())

    def where(self, predicate: Callable[[T], bool]) -> "OrderedQueryable[T]":
        from plonq.queryable import Queryable
        return Queryable(self._sorted()).where(predicate)  # type: ignore[return-value]

    def select(self, selector: Callable[[T], object]) -> "OrderedQueryable[object]":
        from plonq.queryable import Queryable
        return Queryable(self._sorted()).select(selector)  # type: ignore[return-value]

    def to_list(self) -> list[T]:
        return self._sorted()

    def to_tuple(self) -> tuple[T, ...]:
        return tuple(self._sorted())

    def __len__(self) -> int:
        return len(self._sorted())
