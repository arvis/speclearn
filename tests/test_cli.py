from typer.testing import CliRunner

from speclearn.cli import app

runner = CliRunner()


def test_unknown_command_exits_nonzero() -> None:
    result = runner.invoke(app, ["unknowncommand"])
    assert result.exit_code != 0


def test_unknown_command_shows_message_not_traceback() -> None:
    result = runner.invoke(app, ["unknowncommand"])
    assert "Traceback" not in result.output


def test_no_args_exits_zero() -> None:
    result = runner.invoke(app, [])
    assert result.exit_code == 0


def test_no_args_shows_help_not_traceback() -> None:
    result = runner.invoke(app, [])
    assert "Traceback" not in result.output
    assert "speclearn" in result.output.lower()


def test_help_flag_exits_zero() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
