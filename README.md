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

## Documentation

- [API Reference](docs/api.md) — all methods, signatures, and examples
- [Contributing](docs/contributing.md) — dev setup, running tests, publishing

## License

MIT
