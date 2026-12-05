## Overview
Add a new public helper function `click.formatting.format_table` that formats an iterable of rows (each row an iterable of strings) into a simple column‑aligned table string. The function should:
- Accept `rows` (any iterable of iterables of strings) and an optional `col_spacing` (default 2) specifying the number of spaces between columns.
- Compute the maximum display width of each column using `term_len`.
- Pad each cell to its column width with spaces, join columns using the specified spacing, and separate rows with newlines.
- Return an empty string for an empty input.
- End the returned string with a trailing newline (matching Click's help formatting style).

The implementation must live in `src/click/formatting.py` and be importable via `from click.formatting import format_table`.

## Behaviour Details
```python
format_table(rows, col_spacing=2) -> str
```
- `rows` may be any iterable; each inner iterable is converted to a list.
- If rows are empty, return `""`.
- All rows are padded to the same number of columns (missing cells become empty strings).
- Column widths are calculated as the maximum `term_len` of the cells in that column.
- Each cell is left‑justified; padding is added with regular spaces.
- Columns are concatenated with exactly `col_spacing` spaces.
- The final string ends with a newline (`"\n"`).

### Example
```python
>>> from click.formatting import format_table
>>> format_table([["a", "b", "c"], ["longer", "x", "y"]])
'a       b  c\nlonger  x  y\n'
```

## Implementation Notes
- Use the existing `term_len` helper already available in this module.
- Use the already imported `cabc` alias for `collections.abc`.
- Place the new function after the existing `join_options` implementation.
- No changes to existing behaviour are required.

All work should be done inside the `/app` directory (the Click repository). Tests will be run with `pytest` from `/app`.
