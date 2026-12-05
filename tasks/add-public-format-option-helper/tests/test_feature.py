import click
from click.testing import CliRunner
from click.formatting import format_option

@click.command()
def cli_flag():
    click.echo(format_option("--test", True))

@click.command()
def cli_no_flag():
    click.echo(format_option("--test", False))

def test_format_option_flag():
    runner = CliRunner()
    result = runner.invoke(cli_flag)
    assert result.exit_code == 0
    assert result.output.strip() == "--test (flag)"

def test_format_option_no_flag():
    runner = CliRunner()
    result = runner.invoke(cli_no_flag)
    assert result.exit_code == 0
    assert result.output.strip() == "--test"


def test_format_option_default_is_not_flag():
    assert format_option("--test") == "--test"
