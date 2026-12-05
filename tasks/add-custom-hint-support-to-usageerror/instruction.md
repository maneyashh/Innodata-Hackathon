## Overview
Add an optional `hint` parameter to the `click.exceptions.UsageError` class, allowing callers to provide a custom hint string that is displayed before the error message. If a hint is supplied, it should be shown (followed by a newline) instead of the automatically generated "Try '<command> <option>' for help." hint. The default behaviour remains unchanged when `hint` is omitted.

## Details
- **File**: `src/click/exceptions.py`
- **Class**: `UsageError`
- **Constructor signature**: change from `def __init__(self, message: str, ctx: Context | None = None) -> None:` to `def __init__(self, message: str, ctx: Context | None = None, hint: str | None = None) -> None:`.
- Store the passed hint on the instance as `self.hint`.
- Update the `show` method: if `self.hint` is not `None`, use it (ensuring it ends with a newline) as the hint text; otherwise fall back to the existing logic that derives the hint from the command's help option.
- Add a type hint for the new attribute `hint: str | None`.
- Ensure existing functionality and default exit code (`2`) remain unchanged.
- No other files are to be modified.

## Example usage
```python
import click

@click.command()
def cli():
    raise click.UsageError("Invalid input", hint="Check the docs for proper usage")
```
Running the command will display:
```
Usage: cli [OPTIONS]
Try 'cli --help' for help.

Error: Invalid input
```
If a custom hint is supplied, the output will contain the custom hint instead of the "Try ..." line.

## Testing
Write tests using `click.testing.CliRunner` that verify:
1. The custom hint appears in the output when provided.
2. The default auto‑generated hint is omitted when a custom hint is supplied.
3. The exit code remains `2`.

All work should be done inside the `/app` directory and the test suite will be executed with `pytest` from `/app`.
