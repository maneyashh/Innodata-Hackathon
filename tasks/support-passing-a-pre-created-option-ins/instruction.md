Add a new keyword argument ``param`` to the ``click.option`` decorator. When ``param`` is supplied it must be an ``Option`` instance and no other positional arguments or keyword attributes may be given. The decorator should attach the provided ``Option`` directly to the command instead of constructing a new one. Raise ``TypeError`` with a clear message if ``param`` is used together with other arguments.

**Public API changes**
- Signature of ``click.option`` becomes:
  ```python
  def option(*param_decls: str, cls: type[Option] | None = None, param: Option | None = None, **attrs: Any) -> Callable[[FC], FC]:
  ```
- New docstring sections for the ``param`` argument.
- Behaviour: if ``param`` is not ``None`` the decorator uses that instance; otherwise it behaves exactly as before.

**Examples**
```python
import click

class MyOption(click.Option):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.my_flag = True

my_opt = MyOption(["--my"], is_flag=True, default=False)

@click.command()
@click.option(param=my_opt)
def cli(my):
    click.echo(str(my))
```
Running ``cli --my`` prints ``True``.

```python
# Incorrect usage – raises TypeError
@click.command()
@click.option(param=my_opt, is_flag=True)  # <-- error
def bad():
    pass
```
