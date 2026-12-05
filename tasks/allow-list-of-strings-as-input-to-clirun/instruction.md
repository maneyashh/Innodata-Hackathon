Update `CliRunner.isolation` to accept a list or tuple of strings as the `input` argument. When `input` is a sequence, join its elements with a newline character (`"\n"`) to produce the input stream. This should be transparent to existing callers that pass a string, bytes, or file‑like object. Add a short description to the docstring noting the new accepted type.

**Behaviour**
- `CliRunner.isolation(input=seq)` where `seq` is a `list` or `tuple` of strings.
- The sequence is converted to a single string using `"\n".join(seq)` before being passed to `make_input_stream`.
- The rest of the isolation logic remains unchanged.
- No change to exit codes or error messages; the method continues to raise `ValueError` for unsupported `capture` values as before.

**Example**
```python
import click
from click.testing import CliRunner

@click.command()
def cli():
    a = click.prompt('First')
    b = click.prompt('Second')
    click.echo(f"{a}-{b}")

runner = CliRunner(echo_stdin=True)
result = runner.invoke(cli, input=["hello", "world"])
print(result.output)
# Output contains:
# First: hello
# Second: world
# hello-world
```

All work should be done in the `/app` directory. Tests are executed with `pytest` from `/app`.
