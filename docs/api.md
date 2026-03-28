# API Reference

## Filtering

| Method | Description |
|---|---|
| `where(predicate)` | Filter elements by predicate (lazy) |

```python
Queryable([1, 2, 3, 4]).where(lambda x: x > 2).to_list()  # [3, 4]
```

## Projection

| Method | Description |
|---|---|
| `select(selector)` | Project each element to a new form (lazy) |
| `select_many(selector)` | Flatten nested iterables (lazy) |

```python
Queryable([1, 2, 3]).select(lambda x: x * 2).to_list()          # [2, 4, 6]
Queryable([[1, 2], [3, 4]]).select_many(lambda x: x).to_list()  # [1, 2, 3, 4]
```

## Sorting

| Method | Description |
|---|---|
| `order_by(key)` | Sort ascending |
| `order_by_descending(key)` | Sort descending |
| `then_by(key)` | Secondary ascending sort (chains on `OrderedQueryable`) |
| `then_by_descending(key)` | Secondary descending sort |
| `reverse()` | Reverse the sequence |

```python
Queryable(users).order_by(lambda u: u.name).to_list()

Queryable(data) \
    .order_by(lambda x: x.department) \
    .then_by(lambda x: x.name) \
    .to_list()
```

## Set Operations

| Method | Description |
|---|---|
| `distinct()` | Remove duplicates, preserving order |
| `distinct_by(key)` | Remove duplicates by key |
| `union(other)` | Set union (distinct) |
| `union_by(other, key)` | Set union by key |
| `intersect(other)` | Set intersection |
| `intersect_by(other, key)` | Intersection by key |
| `except_for(other)` | Set difference (`except` is a Python keyword) |
| `except_for_by(other, key)` | Difference by key |

```python
Queryable([1, 2, 2, 3]).distinct().to_list()            # [1, 2, 3]
Queryable([1, 2, 3]).union([2, 3, 4]).to_list()         # [1, 2, 3, 4]
Queryable([1, 2, 3]).intersect([2, 3, 4]).to_list()     # [2, 3]
Queryable([1, 2, 3]).except_for([2]).to_list()          # [1, 3]
```

## Aggregation

| Method | Description |
|---|---|
| `count(predicate?)` | Count elements, optionally filtered |
| `sum(selector?)` | Sum of elements or projected values |
| `min(selector?)` | Minimum |
| `max(selector?)` | Maximum |
| `average(selector?)` | Average (raises `NoElementError` if empty) |
| `aggregate(seed, func, result_selector?)` | Fold/reduce |

```python
Queryable([1, 2, 3, 4]).count(lambda x: x % 2 == 0)   # 2
Queryable([1, 2, 3]).sum()                              # 6
Queryable([1, 2, 3]).average()                          # 2.0
Queryable([1, 2, 3, 4]).aggregate(0, lambda acc, x: acc + x)  # 10
```

## Element Operations

| Method | Description |
|---|---|
| `first(predicate?)` | First element — raises `NoElementError` if no match |
| `first_or_default(default?, predicate?)` | First element or default |
| `last(predicate?)` | Last element — raises `NoElementError` if no match |
| `last_or_default(default?, predicate?)` | Last element or default |
| `single(predicate?)` | Exactly one match — raises if 0 or >1 |
| `single_or_default(default?, predicate?)` | One match or default — raises if >1 |
| `element_at(index)` | Element at index — raises `IndexError` if out of range |
| `element_at_or_default(index, default?)` | Element at index or default |
| `default_if_empty(default?)` | Original sequence, or `[default]` if empty |

```python
Queryable([1, 2, 3]).first(lambda x: x > 1)     # 2
Queryable([]).first_or_default(default=0)        # 0
Queryable([42]).single()                         # 42
Queryable([1, 2, 3]).element_at(1)              # 2
```

## Partitioning

| Method | Description |
|---|---|
| `take(n)` | First n elements |
| `take_last(n)` | Last n elements |
| `take_while(predicate)` | Take while predicate holds |
| `skip(n)` | Skip first n elements |
| `skip_last(n)` | Skip last n elements |
| `skip_while(predicate)` | Skip while predicate holds |
| `chunk(size)` | Split into fixed-size chunks |

```python
Queryable([1, 2, 3, 4, 5]).take(3).to_list()               # [1, 2, 3]
Queryable([1, 2, 3, 4, 5]).skip(2).to_list()               # [3, 4, 5]
Queryable([1, 2, 3, 4, 5]).chunk(2).to_list()              # [[1,2],[3,4],[5]]
Queryable([1, 2, 3, 4]).take_while(lambda x: x < 3).to_list()  # [1, 2]
```

## Joining

| Method | Description |
|---|---|
| `join(inner, outer_key, inner_key, result_selector)` | Inner join on matching keys |
| `group_join(inner, outer_key, inner_key, result_selector)` | Each outer element paired with a list of matching inners |

```python
Queryable(customers).join(
    orders,
    outer_key=lambda c: c.id,
    inner_key=lambda o: o.customer_id,
    result_selector=lambda c, o: (c.name, o.product),
).to_list()

Queryable(customers).group_join(
    orders,
    outer_key=lambda c: c.id,
    inner_key=lambda o: o.customer_id,
    result_selector=lambda c, os: (c.name, [o.product for o in os]),
).to_list()
```

## Grouping

| Method | Description |
|---|---|
| `group_by(key, element_selector?, result_selector?)` | Group into `Grouping[TKey, TElement]` objects |
| `to_lookup(key, element_selector?)` | Build a `Lookup` multi-map (terminal) |

`Grouping[TKey, TElement]` has a `.key` property and is iterable over its elements.  
`Lookup[TKey, TElement]` is a multi-map — access with `lookup[key]`, returns `[]` for missing keys.

```python
for group in Queryable(users).group_by(lambda u: u.department):
    print(group.key, list(group))

lookup = Queryable(orders).to_lookup(lambda o: o.customer_id)
customer_orders = lookup[42]  # list of orders for customer 42
```

## Quantifiers

| Method | Description |
|---|---|
| `any(predicate?)` | `True` if any element matches (or sequence is non-empty) |
| `all(predicate)` | `True` if all elements match |
| `contains(value)` | `True` if sequence contains value |
| `sequence_equal(other)` | `True` if both sequences are element-wise equal |

```python
Queryable([1, 2, 3]).any(lambda x: x > 2)   # True
Queryable([2, 4, 6]).all(lambda x: x % 2 == 0)  # True
Queryable([1, 2, 3]).contains(2)             # True
Queryable([1, 2]).sequence_equal([1, 2])     # True
```

## Concatenation & Misc

| Method | Description |
|---|---|
| `concat(other)` | Concatenate two sequences |
| `append(element)` | Append a single element |
| `prepend(element)` | Prepend a single element |
| `zip(other, result_selector?)` | Zip with another sequence |
| `cast(type)` | Cast each element — raises `TypeError` on mismatch |
| `of_type(type)` | Filter to elements that are instances of type |

```python
Queryable([1, 2]).concat([3, 4]).to_list()              # [1, 2, 3, 4]
Queryable([1, 2]).append(3).to_list()                   # [1, 2, 3]
Queryable([1, 2, 3]).zip([4, 5, 6], lambda a, b: a + b).to_list()  # [5, 7, 9]
Queryable([1, "a", 2, "b"]).of_type(int).to_list()     # [1, 2]
```

## Conversion (Terminal)

| Method | Description |
|---|---|
| `to_list()` | `list[T]` |
| `to_tuple()` | `tuple[T, ...]` |
| `to_set()` | `set[T]` |
| `to_dictionary(key, element_selector?)` | `dict` |

```python
Queryable([1, 2, 3]).to_list()    # [1, 2, 3]
Queryable([1, 2, 3]).to_set()     # {1, 2, 3}
Queryable(users).to_dictionary(lambda u: u.id, lambda u: u.name)
```

## Static Generation

| Method | Description |
|---|---|
| `Queryable.range(start, count)` | Sequence of integers starting at `start` |
| `Queryable.repeat(element, count)` | Sequence of `count` repeated elements |
| `Queryable.empty()` | Empty sequence |

```python
Queryable.range(1, 5).to_list()       # [1, 2, 3, 4, 5]
Queryable.repeat("x", 3).to_list()   # ["x", "x", "x"]
Queryable.empty().to_list()           # []
```

## Exceptions

| Exception | When raised |
|---|---|
| `NoElementError` | `first`, `last`, `single`, `average` find no matching element |
| `MoreThanOneElementError` | `single` / `single_or_default` find more than one match |

```python
from plonq import NoElementError, MoreThanOneElementError

try:
    Queryable([]).first()
except NoElementError:
    print("empty sequence")
```
