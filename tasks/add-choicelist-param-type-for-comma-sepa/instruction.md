## Overview
Add a new public param type `ChoiceList` that allows a single option/argument value to represent a list of choices separated by a delimiter (default `,`). Each element is validated using the existing `Choice` logic, preserving case‑sensitivity handling and returning the original choice objects.

## Behaviour
* **Class** `ChoiceList` lives in `src/click/types.py` and subclasses `ParamType`.
* **Constructor** `ChoiceList(choices: Iterable[_ValueT_co], case_sensitive: bool = True, separator: str = ",")`
  * `choices` – same as for `Choice`.
  * `case_sensitive` – forwarded to the internal `Choice` instance.
  * `separator` – string used to split the incoming value (default comma).
* **`convert(value, param, ctx)`**
  * If `value` is a list/tuple, each element is validated.
  * Otherwise `value` is split on `separator`, stripped of surrounding whitespace, empty parts are ignored.
  * Each part is converted via an internal `Choice` instance; any invalid element raises the same `BadParameter` error as `Choice`.
  * Returns a `list` of the original choice objects, preserving order.
* **`name`** – set to `"choicelist"`.
* **`__repr__`** – returns `"ChoiceList([...])"` showing the underlying choices.

## Example usage
```python
@click.command()
@click.option("--colors", type=click.types.ChoiceList(["red", "green", "blue"]))
def cli(colors):
    click.echo(str(colors))

# ``--colors red,blue`` prints "['red', 'blue']"
```

The implementation must not alter existing behaviour of `Choice` or any other type.

All work happens in `/app` (the click repository) and tests are run with `pytest` from `/app`.
