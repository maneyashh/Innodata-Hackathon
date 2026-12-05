import click
from click.testing import CliRunner


def test_positive_float_accepts_positive_value():
    @click.command()
    @click.option("--value", type=click.types.PositiveFloat())
    def cli(value):
        click.echo(f"{value}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--value", "2.5"])
    assert result.exit_code == 0
    assert result.output.strip() == "2.5"


def test_positive_float_rejects_zero_and_negative():
    @click.command()
    @click.option("--value", type=click.types.PositiveFloat())
    def cli(value):
        pass

    runner = CliRunner()
    # Zero should be rejected
    result_zero = runner.invoke(cli, ["--value", "0"])
    assert result_zero.exit_code != 0
    assert "0 is not in the range x>0" in result_zero.output

    # Negative number should be rejected and displayed without trailing .0
    result_neg = runner.invoke(cli, ["--value", "-1"])
    assert result_neg.exit_code != 0
    assert "-1 is not in the range x>0" in result_neg.output


def test_positive_float_non_integer_negative_keeps_decimal():
    @click.command()
    @click.option("--value", type=click.types.PositiveFloat())
    def cli(value):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--value", "-1.5"])
    assert result.exit_code != 0
    assert "-1.5 is not in the range x>0" in result.output
