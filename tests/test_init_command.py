from pathlib import Path
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from speclearn.cli import app
from speclearn.state import SpeclearnState, save_state

runner = CliRunner()

MOCK_LLM_PLAN = "# Project PLAN\n\n## Overview\nA test project."
MOCK_LLM_RULES = "# Rules\n\n## Build order\nModels first."


def _setup_cleared_project(project_dir: Path) -> None:
    spec_dir = project_dir / ".speclearn"
    spec_dir.mkdir(parents=True, exist_ok=True)
    (spec_dir / "plan").mkdir(exist_ok=True)
    (spec_dir / "phases").mkdir(exist_ok=True)
    save_state(
        SpeclearnState(guard_completed=True, plan_cleared=True),
        spec_dir / "state.json",
    )
    import yaml

    with (spec_dir / "config.yml").open("w") as f:
        yaml.safe_dump(
            {"stack": "fastapi", "provider": "claude", "intent": "fun", "schema_version": 1},
            f,
        )
    (spec_dir / "idea.md").write_text("# My API\nA REST API for testing.")
    (spec_dir / "plan" / "role_results.json").write_text("[]")


def make_mock_provider() -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = MOCK_LLM_PLAN
    provider.estimate_tokens.return_value = 100
    return provider


def test_init_without_cleared_plan_exits_with_message(tmp_path: Path) -> None:
    result = runner.invoke(app, ["init", "--project-dir", str(tmp_path)])
    assert result.exit_code != 0
    assert "plan" in result.output.lower()


def test_init_lean_and_learn_shows_warning(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        result = runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path), "--lean", "--learn"],
            input="y\n",
        )
    assert "lean" in result.output.lower() or "learn" in result.output.lower()


def test_init_creates_plan_md(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="y\n",
        )
    assert (tmp_path / ".speclearn" / "PLAN.md").exists()


def test_init_creates_rules_md(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="y\n",
        )
    assert (tmp_path / ".speclearn" / "RULES.md").exists()


def test_init_creates_eight_phase_files(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="y\n",
        )
    phase_files = list((tmp_path / ".speclearn" / "phases").glob("*.md"))
    assert len(phase_files) == 8


def test_init_creates_claude_md_at_project_root(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="y\n",
        )
    assert (tmp_path / "CLAUDE.md").exists()
    content = (tmp_path / "CLAUDE.md").read_text()
    assert "context" in content.lower()


def test_init_aborts_on_no_confirmation(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="n\n",
        )
    assert not (tmp_path / ".speclearn" / "PLAN.md").exists()


def test_init_updates_state_current_phase(tmp_path: Path) -> None:
    _setup_cleared_project(tmp_path)
    mock_provider = make_mock_provider()
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(tmp_path)],
            input="y\n",
        )
    from speclearn.state import load_state

    state = load_state(tmp_path / ".speclearn" / "state.json")
    assert state.current_phase == 1
