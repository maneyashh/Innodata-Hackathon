Add a new read‑only property `Option.is_count_flag` that returns ``True`` when the option was created with ``count=True`` (i.e., ``self.count`` is truthy) and ``False`` otherwise. The property should be documented in the docstring and be part of the public API. No other behaviour should change.

**Behaviour**
- The property is accessed as ``option.is_count_flag`` on any ``click.Option`` instance.
- It returns a ``bool`` reflecting the ``count`` flag passed to the ``Option`` constructor.
- The property must be defined after the existing ``is_bool_flag`` property.

**Examples**
```python
@click.command()
@click.option("--verbose", count=True)
def cli(verbose):
    ...

opt = cli.params[0]
assert opt.is_count_flag is True
```
```python
@click.command()
@click.option("--name")
def cli(name):
    ...

opt = cli.params[0]
assert opt.is_count_flag is False
```
