import click
from click.testing import CliRunner
from click.types import CaseInsensitiveChoice


@click.command()
@click.option('--letter', type=CaseInsensitiveChoice(['A', 'B', 'C']), required=True)
def cli(letter):
    click.echo(letter)


@click.command()
@click.option('--letter', type=CaseInsensitiveChoice(['A', 'B', 'C'], case_sensitive=True), required=True)
def cli_strict(letter):
    click.echo(letter)


def test_case_insensitive_choice_accepts_different_case():
    runner = CliRunner()
    result = runner.invoke(cli, ['--letter', 'b'])
    assert result.exit_code == 0
    assert result.output.strip() == 'B'


def test_case_insensitive_choice_respects_explicit_case_sensitive_flag():
    runner = CliRunner()
    result = runner.invoke(cli_strict, ['--letter', 'b'])
    # Should fail because case_sensitive=True
    assert result.exit_code != 0
    assert "is not one of" in result.output
