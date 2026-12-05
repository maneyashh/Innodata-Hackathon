import click
from click.testing import CliRunner

@click.command()
def cli():
    click.echo("out")
    click.secho("err", err=True)

def test_result_combined_output_property():
    runner = CliRunner()
    result = runner.invoke(cli)
    # The combined_output property should exist and contain both messages.
    assert hasattr(result, "combined_output")
    combined = result.combined_output
    assert "out" in combined
    assert "err" in combined
