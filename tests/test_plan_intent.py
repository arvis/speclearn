from pathlib import Path

import pytest
from typer.testing import CliRunner

from speclearn.cli import app
from speclearn.config import config_exists, load_config
from speclearn.state import SpeclearnState, save_state

runner = CliRunner()


def test_plan_creates_speclearn_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert (tmp_path / ".speclearn").exists()


def test_plan_saves_config_yml(tmp_path: Path) -> None:
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert config_exists(tmp_path / ".speclearn" / "config.yml")


def test_plan_saves_correct_intent(tmp_path: Path) -> None:
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    config = load_config(tmp_path / ".speclearn" / "config.yml")
    assert config.intent == "fun"


def test_plan_product_without_guard_shows_hard_warning(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        ["plan", "--project-dir", str(tmp_path)],
        input="1\nno\n",
    )
    assert result.exit_code != 0 or "RISKS" in result.output


def test_plan_with_cleared_plan_warns_before_override(tmp_path: Path) -> None:
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    save_state(
        SpeclearnState(guard_completed=True, plan_cleared=True),
        spec_dir / "state.json",
    )
    result = runner.invoke(
        app,
        ["plan", "--project-dir", str(tmp_path)],
        input="N\n",
    )
    assert "already exists" in result.output.lower() or result.exit_code != 0


def test_plan_creates_plan_subdirectory(tmp_path: Path) -> None:
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert (tmp_path / ".speclearn" / "plan").exists()


def test_invalid_intent_choice_handled_gracefully(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        ["plan", "--project-dir", str(tmp_path)],
        input="99\n4\nACCEPT\n",
    )
    assert "Traceback" not in result.output


def test_plan_creates_idea_md_template_when_missing(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        ["plan", "--project-dir", str(tmp_path)],
        input="4\nACCEPT\n",
    )
    idea_path = tmp_path / ".speclearn" / "idea.md"
    assert idea_path.exists(), f"idea.md not created. Output: {result.output}"
    content = idea_path.read_text()
    assert "What are you building" in content


def test_plan_uses_guard_intent_from_state(tmp_path: Path) -> None:
    from speclearn.state import SpeclearnState, save_state

    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    save_state(
        SpeclearnState(guard_completed=True, guard_intent="fun"),
        spec_dir / "state.json",
    )
    result = runner.invoke(
        app,
        ["plan", "--project-dir", str(tmp_path)],
        input="",
    )
    assert "fun" in result.output.lower()
