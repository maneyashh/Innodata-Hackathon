import pytest
import click
from click.testing import CliRunner


class MyOption(click.Option):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.my_flag = True


def test_option_accepts_precreated_option_instance():
    my_opt = MyOption(["--my"], is_flag=True, default=False)

    @click.command()
    @click.option(param=my_opt)
    def cli(my):
        click.echo(str(my))

    runner = CliRunner()
    result = runner.invoke(cli, ["--my"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"


def test_option_raises_type_error_when_param_and_other_args_given():
    my_opt = MyOption(["--my"], is_flag=True, default=False)

    with pytest.raises(TypeError) as excinfo:
        @click.command()
        @click.option(param=my_opt, is_flag=True)  # invalid usage
        def bad():
            pass

    assert str(excinfo.value) == "When 'param' is provided, no other arguments may be given"
