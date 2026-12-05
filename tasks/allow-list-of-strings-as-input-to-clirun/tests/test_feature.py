import click
from click.testing import CliRunner


@click.command()
def cli():
    a = click.prompt('First')
    b = click.prompt('Second')
    click.echo(f"{a}-{b}")


def test_cli_runner_accepts_list_input():
    runner = CliRunner(echo_stdin=True)
    result = runner.invoke(cli, input=["hello", "world"])
    # The prompts and the echoed input should appear in the output.
    assert "First: hello" in result.output
    assert "Second: world" in result.output
    # The command echoes the collected values.
    assert "hello-world" in result.output
    # Ensure the command exited successfully.
    assert result.exit_code == 0
