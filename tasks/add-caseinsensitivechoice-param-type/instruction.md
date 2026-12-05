Add a new public ParamType subclass `CaseInsensitiveChoice` that behaves like `click.types.Choice` but defaults to case‑insensitive matching. It should accept the same arguments as `Choice` (an iterable of choices and an optional `case_sensitive` flag) and pass them to the base class, defaulting `case_sensitive` to `False`. The class must be importable via `from click.types import CaseInsensitiveChoice` and usable in commands and options.

**Behaviour**
- `CaseInsensitiveChoice(choices, case_sensitive=False)` creates a choice type where supplied values are matched case‑insensitively.
- If the caller passes `case_sensitive=True`, the behaviour mirrors the regular `Choice` (i.e., case‑sensitive).
- The returned value from conversion is the original choice object, exactly as `Choice` does.

**Examples**
```python
import click
from click.types import CaseInsensitiveChoice

@click.command()
@click.option('--letter', type=CaseInsensitiveChoice(['A', 'B', 'C']), required=True)
def cli(letter):
    click.echo(letter)

# ``click`` will accept "b" and echo "B"
```
```python
# Overriding to be case‑sensitive
@click.command()
@click.option('--letter', type=CaseInsensitiveChoice(['A', 'B', 'C'], case_sensitive=True), required=True)
def cli2(letter):
    click.echo(letter)
# Passing "b" now fails with a choice error.
```

Implement the class in `src/click/types.py` and ensure it does not alter existing `Choice` behaviour. Tests are run with `pytest` from the repository root.
