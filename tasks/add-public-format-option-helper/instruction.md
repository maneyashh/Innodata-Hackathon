Add a new public function `format_option(option: str, is_flag: bool = False) -> str` to `click.formatting`. The function returns the option string unchanged unless `is_flag` is ``True``, in which case it appends ``" (flag)"``. The function should be documented with a docstring. No changes to existing behaviour are required.

**Example**
```python
from click.formatting import format_option

assert format_option("--verbose", True) == "--verbose (flag)"
assert format_option("--output", False) == "--output"
```

The implementation should be added after the existing `HelpFormatter.getvalue` method, keeping the original method unchanged. Tests will be run with `pytest` from the repository root (`/app`).
