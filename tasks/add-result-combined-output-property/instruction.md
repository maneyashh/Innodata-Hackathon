### Overview
Add a new read‑only property ``combined_output`` to the ``Result`` class in **click.testing**.

### Behaviour
- The property returns a single string that concatenates the captured ``stdout`` and ``stderr`` streams.
- It decodes the underlying ``stdout_bytes`` and ``stderr_bytes`` using UTF‑8 with ``replace`` error handling.
- The two streams are simply concatenated in the order *stdout then stderr* (the exact interleaving order is not preserved, which matches the existing capture model).
- The property is documented and type‑annotated.
- No existing behaviour is altered; the property is an addition.

### Example
```python
@click.command()
def cli():
    click.echo('out')
    click.secho('err', err=True)

runner = CliRunner()
result = runner.invoke(cli)
assert result.combined_output == 'out\nerr\n'
```

The work should be done in the repository root under `/app`. Tests are executed with ``pytest`` from that directory.

### Implementation steps
1. Locate the ``class Result`` definition in ``src/click/testing.py``.
2. Insert the new ``combined_output`` property directly after the class docstring (or any existing method) without removing any existing code.
3. Ensure the property uses ``self.stdout_bytes`` and ``self.stderr_bytes`` attributes, which are already present on ``Result``.
4. Add a short docstring explaining the purpose.
5. Run the test suite to confirm all existing tests still pass and the new tests succeed.
