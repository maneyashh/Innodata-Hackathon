import click
from click.testing import CliRunner

def test_usage_error_custom_hint_shown():
    @click.command()
    def cli():
        # Raise with a custom hint
        raise click.UsageError("boom", hint="Custom hint for the user")

    result = CliRunner().invoke(cli)
    # Click uses exit code 2 for UsageError
    assert result.exit_code == 2
    # The custom hint should be present
    assert "Custom hint for the user" in result.output
    # The default auto‑generated hint should not appear
    assert "Try" not in result.output
