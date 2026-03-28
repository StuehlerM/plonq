from __future__ import annotations

import itertools
from typing import (
    Callable,
    Generic,
    Iterable,
    Iterator,
    Optional,
    Type,
    TypeVar,
    Union,
    overload,
)

from plonq.exceptions import MoreThanOneElementError, NoElementError
from plonq.grouping import Grouping
from plonq.lookup import Lookup
from plonq.ordered import OrderedQueryable

T = TypeVar("T")
T2 = TypeVar("T2")
TKey = TypeVar("TKey")
TElement = TypeVar("TElement")
TResult = TypeVar("TResult")

_MISSING = object()


class Queryable(Generic[T]):
    """A lazy, chainable query over any iterable."""

    def __init__(self, source: Iterable[T]) -> None:
        self._source = source

    # ------------------------------------------------------------------
    # Iteration protocol
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[T]:
        return iter(self._source)

    def __len__(self) -> int:
        return sum(1 for _ in self._source)

    # ------------------------------------------------------------------
    # Filtering & Projection
    # ------------------------------------------------------------------

    def where(self, predicate: Callable[[T], bool]) -> Queryable[T]:
        """Filter elements by a predicate (lazy)."""
        return Queryable(x for x in self._source if predicate(x))

    def select(self, selector: Callable[[T], TResult]) -> Queryable[TResult]:
        """Project each element to a new form (lazy)."""
        return Queryable(selector(x) for x in self._source)

    def select_many(self, selector: Callable[[T], Iterable[TResult]]) -> Queryable[TResult]:
        """Flatten nested iterables (lazy)."""
        return Queryable(itertools.chain.from_iterable(selector(x) for x in self._source))

    # ------------------------------------------------------------------
    # Sorting
    # ------------------------------------------------------------------

    def order_by(self, key_selector: Callable[[T], object]) -> OrderedQueryable[T]:
        """Sort ascending by key (lazy until consumed)."""
        return OrderedQueryable(self._source, [(key_selector, False)])

    def order_by_descending(self, key_selector: Callable[[T], object]) -> OrderedQueryable[T]:
        """Sort descending by key (lazy until consumed)."""
        return OrderedQueryable(self._source, [(key_selector, True)])

    def reverse(self) -> Queryable[T]:
        """Reverse the sequence (forces evaluation)."""
        return Queryable(reversed(list(self._source)))

    # ------------------------------------------------------------------
    # Set operations
    # ------------------------------------------------------------------

    def distinct(self) -> Queryable[T]:
        """Return distinct elements preserving order (lazy)."""
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                if x not in seen:
                    seen.add(x)
                    yield x
        return Queryable(_gen())

    def distinct_by(self, key_selector: Callable[[T], object]) -> Queryable[T]:
        """Return elements with distinct keys preserving order (lazy)."""
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                k = key_selector(x)
                if k not in seen:
                    seen.add(k)
                    yield x
        return Queryable(_gen())

    def union(self, other: Iterable[T]) -> Queryable[T]:
        """Distinct union of two sequences (lazy)."""
        return Queryable(itertools.chain(self._source, other)).distinct()

    def union_by(self, other: Iterable[T], key_selector: Callable[[T], object]) -> Queryable[T]:
        """Distinct union by key (lazy)."""
        return Queryable(itertools.chain(self._source, other)).distinct_by(key_selector)

    def intersect(self, other: Iterable[T]) -> Queryable[T]:
        """Elements present in both sequences, distinct, preserving order (lazy)."""
        other_set = set(other)  # type: ignore[arg-type]
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                if x in other_set and x not in seen:
                    seen.add(x)
                    yield x
        return Queryable(_gen())

    def intersect_by(self, other: Iterable[object], key_selector: Callable[[T], object]) -> Queryable[T]:
        """Intersect by key (lazy)."""
        other_keys = set(other)
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                k = key_selector(x)
                if k in other_keys and k not in seen:
                    seen.add(k)
                    yield x
        return Queryable(_gen())

    def except_for(self, other: Iterable[T]) -> Queryable[T]:
        """Elements in self but not in other, distinct (lazy)."""
        other_set = set(other)  # type: ignore[arg-type]
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                if x not in other_set and x not in seen:
                    seen.add(x)
                    yield x
        return Queryable(_gen())

    def except_for_by(self, other: Iterable[object], key_selector: Callable[[T], object]) -> Queryable[T]:
        """Except by key (lazy)."""
        other_keys = set(other)
        def _gen() -> Iterator[T]:
            seen: set[object] = set()
            for x in self._source:
                k = key_selector(x)
                if k not in other_keys and k not in seen:
                    seen.add(k)
                    yield x
        return Queryable(_gen())

    # ------------------------------------------------------------------
    # Aggregation
    # ------------------------------------------------------------------

    def count(self, predicate: Optional[Callable[[T], bool]] = None) -> int:
        """Count elements, optionally filtered by predicate."""
        if predicate is None:
            return sum(1 for _ in self._source)
        return sum(1 for x in self._source if predicate(x))

    def sum(self, selector: Optional[Callable[[T], float]] = None) -> float:
        """Sum of elements or projected values."""
        if selector is None:
            return builtins_sum(self._source)  # type: ignore[arg-type]
        return builtins_sum(selector(x) for x in self._source)

    def min(self, selector: Optional[Callable[[T], object]] = None) -> object:
        """Minimum element or projected minimum."""
        if selector is None:
            return builtins_min(self._source)  # type: ignore[arg-type]
        return builtins_min(selector(x) for x in self._source)

    def max(self, selector: Optional[Callable[[T], object]] = None) -> object:
        """Maximum element or projected maximum."""
        if selector is None:
            return builtins_max(self._source)  # type: ignore[arg-type]
        return builtins_max(selector(x) for x in self._source)

    def average(self, selector: Optional[Callable[[T], float]] = None) -> float:
        """Average of elements or projected values."""
        items = list(selector(x) for x in self._source) if selector else list(self._source)  # type: ignore[arg-type]
        if not items:
            raise NoElementError("Sequence contains no elements")
        return builtins_sum(items) / len(items)  # type: ignore[arg-type]

    def aggregate(
        self,
        seed: object,
        func: Callable[[object, T], object],
        result_selector: Optional[Callable[[object], object]] = None,
    ) -> object:
        """Fold the sequence using seed and accumulator function."""
        acc = seed
        for x in self._source:
            acc = func(acc, x)
        return result_selector(acc) if result_selector else acc

    # ------------------------------------------------------------------
    # Element operations
    # ------------------------------------------------------------------

    def first(self, predicate: Optional[Callable[[T], bool]] = None) -> T:
        """Return first element (or first matching predicate). Raises NoElementError."""
        for x in self._source:
            if predicate is None or predicate(x):
                return x
        raise NoElementError("Sequence contains no matching element")

    def first_or_default(
        self,
        default: object = None,
        predicate: Optional[Callable[[T], bool]] = None,
    ) -> object:
        """Return first element or default."""
        for x in self._source:
            if predicate is None or predicate(x):
                return x
        return default

    def last(self, predicate: Optional[Callable[[T], bool]] = None) -> T:
        """Return last element (or last matching predicate). Raises NoElementError."""
        result = _MISSING
        for x in self._source:
            if predicate is None or predicate(x):
                result = x
        if result is _MISSING:
            raise NoElementError("Sequence contains no matching element")
        return result  # type: ignore[return-value]

    def last_or_default(
        self,
        default: object = None,
        predicate: Optional[Callable[[T], bool]] = None,
    ) -> object:
        """Return last element or default."""
        result: object = default
        for x in self._source:
            if predicate is None or predicate(x):
                result = x
        return result

    def single(self, predicate: Optional[Callable[[T], bool]] = None) -> T:
        """Return the only element. Raises if 0 or >1 match."""
        result = _MISSING
        for x in self._source:
            if predicate is None or predicate(x):
                if result is not _MISSING:
                    raise MoreThanOneElementError("Sequence contains more than one matching element")
                result = x
        if result is _MISSING:
            raise NoElementError("Sequence contains no matching element")
        return result  # type: ignore[return-value]

    def single_or_default(
        self,
        default: object = None,
        predicate: Optional[Callable[[T], bool]] = None,
    ) -> object:
        """Return the only element or default. Raises if >1 match."""
        result = _MISSING
        for x in self._source:
            if predicate is None or predicate(x):
                if result is not _MISSING:
                    raise MoreThanOneElementError("Sequence contains more than one matching element")
                result = x
        return default if result is _MISSING else result

    def element_at(self, index: int) -> T:
        """Return element at index. Raises IndexError if out of range."""
        for i, x in enumerate(self._source):
            if i == index:
                return x
        raise IndexError(f"Index {index} is out of range")

    def element_at_or_default(self, index: int, default: object = None) -> object:
        """Return element at index or default."""
        for i, x in enumerate(self._source):
            if i == index:
                return x
        return default

    def default_if_empty(self, default: Optional[T] = None) -> Queryable[Optional[T]]:
        """Return the sequence, or a single default element if empty."""
        def _gen() -> Iterator[Optional[T]]:
            found = False
            for x in self._source:
                found = True
                yield x
            if not found:
                yield default
        return Queryable(_gen())

    # ------------------------------------------------------------------
    # Partitioning
    # ------------------------------------------------------------------

    def take(self, count: int) -> Queryable[T]:
        """Take first n elements (lazy)."""
        return Queryable(itertools.islice(self._source, count))

    def take_last(self, count: int) -> Queryable[T]:
        """Take last n elements (forces evaluation)."""
        return Queryable(list(self._source)[-count:] if count > 0 else [])

    def take_while(self, predicate: Callable[[T], bool]) -> Queryable[T]:
        """Take elements while predicate holds (lazy)."""
        return Queryable(itertools.takewhile(predicate, self._source))

    def skip(self, count: int) -> Queryable[T]:
        """Skip first n elements (lazy)."""
        return Queryable(itertools.islice(self._source, count, None))

    def skip_last(self, count: int) -> Queryable[T]:
        """Skip last n elements (forces evaluation)."""
        data = list(self._source)
        return Queryable(data[: len(data) - count] if count > 0 else data)

    def skip_while(self, predicate: Callable[[T], bool]) -> Queryable[T]:
        """Skip elements while predicate holds (lazy)."""
        return Queryable(itertools.dropwhile(predicate, self._source))

    def chunk(self, size: int) -> Queryable[list[T]]:
        """Split into chunks of given size (lazy)."""
        if size <= 0:
            raise ValueError("Chunk size must be positive")
        def _gen() -> Iterator[list[T]]:
            it = iter(self._source)
            while True:
                batch = list(itertools.islice(it, size))
                if not batch:
                    break
                yield batch
        return Queryable(_gen())

    # ------------------------------------------------------------------
    # Joining
    # ------------------------------------------------------------------

    def join(
        self,
        inner: Iterable[T2],
        outer_key: Callable[[T], object],
        inner_key: Callable[[T2], object],
        result_selector: Callable[[T, T2], TResult],
    ) -> Queryable[TResult]:
        """Inner join two sequences on matching keys (forces inner evaluation)."""
        inner_lookup: dict[object, list[T2]] = {}
        for item in inner:
            k = inner_key(item)
            inner_lookup.setdefault(k, []).append(item)
        def _gen() -> Iterator[TResult]:
            for o in self._source:
                k = outer_key(o)
                for i in inner_lookup.get(k, []):
                    yield result_selector(o, i)
        return Queryable(_gen())

    def group_join(
        self,
        inner: Iterable[T2],
        outer_key: Callable[[T], object],
        inner_key: Callable[[T2], object],
        result_selector: Callable[[T, list[T2]], TResult],
    ) -> Queryable[TResult]:
        """Group join: each outer element paired with a list of matching inners."""
        inner_lookup: dict[object, list[T2]] = {}
        for item in inner:
            k = inner_key(item)
            inner_lookup.setdefault(k, []).append(item)
        def _gen() -> Iterator[TResult]:
            for o in self._source:
                k = outer_key(o)
                yield result_selector(o, inner_lookup.get(k, []))
        return Queryable(_gen())

    # ------------------------------------------------------------------
    # Grouping
    # ------------------------------------------------------------------

    def group_by(
        self,
        key_selector: Callable[[T], TKey],
        element_selector: Optional[Callable[[T], TElement]] = None,
        result_selector: Optional[Callable[[TKey, Grouping[TKey, TElement]], object]] = None,
    ) -> Queryable[object]:
        """Group elements by key (forces evaluation)."""
        groups: dict[object, list[object]] = {}
        for x in self._source:
            k: object = key_selector(x)
            elem: object = element_selector(x) if element_selector else x
            groups.setdefault(k, []).append(elem)
        groupings = [Grouping(k, list(v)) for k, v in groups.items()]  # type: ignore[type-var]
        if result_selector:
            return Queryable(result_selector(g.key, g) for g in groupings)  # type: ignore[arg-type]
        return Queryable(groupings)

    def to_lookup(
        self,
        key_selector: Callable[[T], TKey],
        element_selector: Optional[Callable[[T], TElement]] = None,
    ) -> Lookup[TKey, TElement]:
        """Build a Lookup multi-map (terminal)."""
        data: dict[object, list[object]] = {}
        for x in self._source:
            k: object = key_selector(x)
            elem: object = element_selector(x) if element_selector else x
            data.setdefault(k, []).append(elem)
        return Lookup(data)  # type: ignore[arg-type,return-value]

    # ------------------------------------------------------------------
    # Quantifiers
    # ------------------------------------------------------------------

    def any(self, predicate: Optional[Callable[[T], bool]] = None) -> bool:
        """Return True if any element satisfies the predicate (or sequence is non-empty)."""
        for x in self._source:
            if predicate is None or predicate(x):
                return True
        return False

    def all(self, predicate: Callable[[T], bool]) -> bool:
        """Return True if all elements satisfy the predicate."""
        for x in self._source:
            if not predicate(x):
                return False
        return True

    def contains(self, value: T) -> bool:
        """Return True if the sequence contains value."""
        for x in self._source:
            if x == value:
                return True
        return False

    def sequence_equal(self, other: Iterable[T]) -> bool:
        """Return True if both sequences have the same elements in the same order."""
        return list(self._source) == list(other)

    # ------------------------------------------------------------------
    # Concatenation & misc
    # ------------------------------------------------------------------

    def concat(self, other: Iterable[T]) -> Queryable[T]:
        """Concatenate two sequences (lazy)."""
        return Queryable(itertools.chain(self._source, other))

    def append(self, element: T) -> Queryable[T]:
        """Append a single element (lazy)."""
        return Queryable(itertools.chain(self._source, [element]))

    def prepend(self, element: T) -> Queryable[T]:
        """Prepend a single element (lazy)."""
        return Queryable(itertools.chain([element], self._source))

    def zip(
        self,
        other: Iterable[T2],
        result_selector: Optional[Callable[[T, T2], TResult]] = None,
    ) -> Queryable[object]:
        """Zip with another sequence, optionally projecting results (lazy)."""
        if result_selector:
            return Queryable(result_selector(a, b) for a, b in builtins_zip(self._source, other))
        return Queryable(builtins_zip(self._source, other))

    def cast(self, type_: Type[TResult]) -> Queryable[TResult]:
        """Cast each element to type_ (lazy, raises TypeError on mismatch)."""
        def _gen() -> Iterator[TResult]:
            for x in self._source:
                if not isinstance(x, type_):
                    raise TypeError(f"Cannot cast {type(x).__name__} to {type_.__name__}")
                yield x
        return Queryable(_gen())

    def of_type(self, type_: Type[TResult]) -> Queryable[TResult]:
        """Filter to elements that are instances of type_ (lazy)."""
        return Queryable(x for x in self._source if isinstance(x, type_))  # type: ignore[misc]

    # ------------------------------------------------------------------
    # Conversion (terminal)
    # ------------------------------------------------------------------

    def to_list(self) -> list[T]:
        """Evaluate the pipeline and return a list."""
        return list(self._source)

    def to_tuple(self) -> tuple[T, ...]:
        """Evaluate the pipeline and return a tuple."""
        return tuple(self._source)

    def to_set(self) -> set[T]:
        """Evaluate the pipeline and return a set."""
        return set(self._source)

    def to_dictionary(
        self,
        key_selector: Callable[[T], object],
        element_selector: Optional[Callable[[T], object]] = None,
    ) -> dict[object, object]:
        """Evaluate the pipeline and return a dict."""
        if element_selector:
            return {key_selector(x): element_selector(x) for x in self._source}
        return {key_selector(x): x for x in self._source}

    # ------------------------------------------------------------------
    # Static generation
    # ------------------------------------------------------------------

    @staticmethod
    def range(start: int, count: int) -> Queryable[int]:
        """Generate a sequence of integers starting at start."""
        return Queryable(range(start, start + count))

    @staticmethod
    def repeat(element: T, count: int) -> Queryable[T]:
        """Generate a sequence of count repeated elements."""
        return Queryable(itertools.repeat(element, count))

    @staticmethod
    def empty() -> Queryable[T]:
        """Return an empty sequence."""
        return Queryable(iter([]))

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return f"Queryable({list(self._source)!r})"


# Aliases to avoid shadowing builtins inside the class body
builtins_sum = sum
builtins_min = min
builtins_max = max
builtins_zip = zip
