import click
from click.testing import CliRunner
from click.types import ChoiceList


def test_choicelist_basic():
    @click.command()
    @click.option("--colors", type=ChoiceList(["red", "green", "blue"]))
    def cli(colors):
        click.echo(",".join(colors))

    runner = CliRunner()
    result = runner.invoke(cli, ["--colors", "red,blue"])
    assert result.exit_code == 0
    assert result.output.strip() == "red,blue"


def test_choicelist_case_insensitive():
    @click.command()
    @click.option(
        "--opts",
        type=ChoiceList(["A", "B", "C"], case_sensitive=False),
    )
    def cli(opts):
        click.echo("|".join(opts))

    runner = CliRunner()
    result = runner.invoke(cli, ["--opts", "a,c"])
    assert result.exit_code == 0
    assert result.output.strip() == "A|C"


def test_choicelist_invalid_value():
    @click.command()
    @click.option("--vals", type=ChoiceList(["x", "y"]))
    def cli(vals):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--vals", "x,z"])
    # Click should exit with a non‑zero code and display an error.
    assert result.exit_code != 0
    assert "Invalid value for '--vals'" in result.output
    # The error message should mention the invalid token 'z'.
    assert "'z'" in result.output


def test_choicelist_name_and_repr():
    param_type = ChoiceList(["a", "b"])
    assert param_type.name == "choicelist"
    assert repr(param_type) == "ChoiceList(['a', 'b'])"


def test_choicelist_case_sensitive_by_default():
    @click.command()
    @click.option("--colors", type=ChoiceList(["Red", "Green"]))
    def cli(colors):
        click.echo(",".join(colors))

    runner = CliRunner()
    result = runner.invoke(cli, ["--colors", "red"])
    assert result.exit_code != 0
    assert "'red'" in result.output
