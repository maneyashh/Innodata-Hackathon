import click
from click.testing import CliRunner


def test_is_count_flag_true():
    @click.command()
    @click.option("--verbose", count=True)
    def cli(verbose):
        click.echo(str(verbose))

    # Retrieve the Option instance from the command
    opt = cli.params[0]
    assert hasattr(opt, "is_count_flag")
    assert opt.is_count_flag is True


def test_is_count_flag_false():
    @click.command()
    @click.option("--name")
    def cli(name):
        click.echo(name or "")

    opt = cli.params[0]
    assert opt.is_count_flag is False
