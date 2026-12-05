import pytest
from click.formatting import format_table

def test_format_table_basic():
    result = format_table([["a", "b", "c"], ["longer", "x", "y"]])
    expected = "a       b  c\nlonger  x  y\n"
    assert result == expected

def test_format_table_empty():
    assert format_table([]) == ""
