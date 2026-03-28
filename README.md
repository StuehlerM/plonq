# plonq

LINQ-style lazy queries for Python.

```python
from plonq import Queryable

result = (
    Queryable(users)
    .where(lambda u: u.age >= 18)
    .order_by(lambda u: u.name)
    .select(lambda u: u.email)
    .to_list()
)
```

## Installation

```bash
pip install plonq
```

## Features

- **Lazy evaluation** — pipelines are generators; nothing runs until a terminal method is called
- **Fully typed** — generic `Queryable[T]` with complete type hints for IDE autocompletion and mypy
- **Chainable** — every intermediate method returns a new `Queryable`, keeping pipelines immutable
- **Complete LINQ surface** — all standard LINQ-to-Objects operations

## API Reference

### Filtering
| Method | Description |
|---|---|
| `where(predicate)` | Filter elements |

### Projection
| Method | Description |
|---|---|
| `select(selector)` | Project each element |
| `select_many(selector)` | Flatten nested iterables |

### Sorting
| Method | Description |
|---|---|
| `order_by(key)` | Sort ascending |
| `order_by_descending(key)` | Sort descending |
| `then_by(key)` | Secondary ascending sort |
| `then_by_descending(key)` | Secondary descending sort |
| `reverse()` | Reverse the sequence |

### Set Operations
| Method | Description |
|---|---|
| `distinct()` | Remove duplicates |
| `distinct_by(key)` | Remove duplicates by key |
| `union(other)` | Set union |
| `union_by(other, key)` | Set union by key |
| `intersect(other)` | Set intersection |
| `intersect_by(other, key)` | Intersection by key |
| `except_for(other)` | Set difference |
| `except_for_by(other, key)` | Difference by key |

### Aggregation
| Method | Description |
|---|---|
| `count(predicate?)` | Count elements |
| `sum(selector?)` | Sum |
| `min(selector?)` | Minimum |
| `max(selector?)` | Maximum |
| `average(selector?)` | Average |
| `aggregate(seed, func, result_selector?)` | Fold/reduce |

### Element Operations
| Method | Description |
|---|---|
| `first(predicate?)` | First element (raises `NoElementError` if empty) |
| `first_or_default(default?, predicate?)` | First or default |
| `last(predicate?)` | Last element |
| `last_or_default(default?, predicate?)` | Last or default |
| `single(predicate?)` | Exactly one element |
| `single_or_default(default?, predicate?)` | One or default |
| `element_at(index)` | Element at index |
| `element_at_or_default(index, default?)` | Element at index or default |
| `default_if_empty(default?)` | Sequence or `[default]` if empty |

### Partitioning
| Method | Description |
|---|---|
| `take(n)` | First n elements |
| `take_last(n)` | Last n elements |
| `take_while(predicate)` | Take while predicate holds |
| `skip(n)` | Skip first n elements |
| `skip_last(n)` | Skip last n elements |
| `skip_while(predicate)` | Skip while predicate holds |
| `chunk(size)` | Split into fixed-size chunks |

### Joining
| Method | Description |
|---|---|
| `join(inner, outer_key, inner_key, result_selector)` | Inner join |
| `group_join(inner, outer_key, inner_key, result_selector)` | Group join |

### Grouping
| Method | Description |
|---|---|
| `group_by(key, element_selector?, result_selector?)` | Group into `Grouping[TKey, TElement]` |
| `to_lookup(key, element_selector?)` | Build a `Lookup` multi-map (terminal) |

### Quantifiers
| Method | Description |
|---|---|
| `any(predicate?)` | Any element matches |
| `all(predicate)` | All elements match |
| `contains(value)` | Sequence contains value |
| `sequence_equal(other)` | Element-wise equality |

### Concatenation & Misc
| Method | Description |
|---|---|
| `concat(other)` | Concatenate sequences |
| `append(element)` | Append single element |
| `prepend(element)` | Prepend single element |
| `zip(other, result_selector?)` | Zip two sequences |
| `cast(type)` | Cast all elements (raises `TypeError` on mismatch) |
| `of_type(type)` | Filter to instances of type |

### Conversion (Terminal)
| Method | Description |
|---|---|
| `to_list()` | `list[T]` |
| `to_tuple()` | `tuple[T, ...]` |
| `to_set()` | `set[T]` |
| `to_dictionary(key, element_selector?)` | `dict` |

### Static Generation
| Method | Description |
|---|---|
| `Queryable.range(start, count)` | Integer range |
| `Queryable.repeat(element, count)` | Repeated element |
| `Queryable.empty()` | Empty sequence |

## Exceptions

| Exception | When raised |
|---|---|
| `NoElementError` | `first`, `last`, `single` find no match |
| `MoreThanOneElementError` | `single` / `single_or_default` find >1 match |

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
