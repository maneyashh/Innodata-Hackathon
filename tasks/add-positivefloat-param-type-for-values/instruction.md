## Description
Create a new public param type `PositiveFloat` that only accepts floating‑point values strictly greater than zero. It should be a thin subclass of the existing `FloatRange` with `min=0` and `min_open=True`.

* In **src/click/types.py** add the class implementation after the `FloatRange` definition.
* The class must have a docstring explaining its purpose and a `__init__` that calls `super().__init__(min=0, min_open=True)`.
* Ensure the class is importable via `from click.types import PositiveFloat`.

## Behaviour
* When used as a parameter type, `PositiveFloat` should accept any positive float (e.g. `0.1`, `5`).
* It must reject zero and negative numbers. The error message should be the same as the generic `FloatRange` error, but the offending value should be displayed without a trailing `.0` when it is an integer value (e.g. `-1` instead of `-1.0`).
* The range description shown in help should be `x>0`.

## Examples
```python
@click.command()
@click.option("--value", type=click.types.PositiveFloat())
def cli(value):
    click.echo(f"{value}")
```
Running `cli --value 2` prints `2.0`.
Running `cli --value -1` fails with:
```
Error: Invalid value for '--value': -1 is not in the range x>0.
```
