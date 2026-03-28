# Contributing

## Development setup

```bash
git clone https://github.com/StuehlerM/plonq.git
cd plonq
pip install -e ".[dev]"
```

This installs plonq in editable mode along with `pytest` and `mypy`.

## Running tests

```bash
pytest
```

Run a specific test file:

```bash
pytest tests/test_filtering.py -v
```

## Type checking

```bash
mypy src/plonq
```

The project targets `mypy --strict`. All public methods must be fully annotated.

## Project structure

```
src/plonq/
├── __init__.py       # Public API exports
├── queryable.py      # Queryable[T] — all operations
├── ordered.py        # OrderedQueryable[T] for then_by chaining
├── grouping.py       # Grouping[TKey, TElement]
├── lookup.py         # Lookup[TKey, TElement] multi-map
└── exceptions.py     # NoElementError, MoreThanOneElementError

tests/
├── conftest.py
├── test_filtering.py
├── test_projection.py
├── test_sorting.py
├── test_set_ops.py
├── test_aggregation.py
├── test_element_ops.py
├── test_partitioning.py
├── test_joining.py
├── test_grouping.py
├── test_quantifiers.py
├── test_concatenation.py
├── test_misc.py
├── test_conversion.py
└── test_generation.py
```

## Adding a new method

1. Implement the method in `src/plonq/queryable.py` (or `ordered.py` if sorting-related)
2. Export it from `__init__.py` if it's a new type
3. Add tests in the relevant `tests/test_*.py` file
4. Update [docs/api.md](api.md)

## CI

GitHub Actions runs on every push and pull request to `main`:
- `pytest` on Python 3.14
- `mypy --strict`

Both must pass before merging.

## Releasing

See [publish.md](../publish.md) for the full release and PyPI publishing workflow.
