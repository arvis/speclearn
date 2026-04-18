import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from speclearn.cli import app

runner = CliRunner()

MOCK_LLM_PLAN = """# Project PLAN

## Overview
A test project for integration testing.

## Phases
Phase 1 — Models
Phase 2 — Schemas
"""

MOCK_LLM_RULES = """# Rules

## Build order
Models first.
"""


@pytest.fixture
def mock_provider() -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = MOCK_LLM_PLAN
    provider.estimate_tokens.return_value = 500
    return provider


@pytest.fixture
def project_dir(tmp_path: Path) -> Path:
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    (spec_dir / "idea.md").write_text("# My API\nA simple REST API for tracking books.")
    return tmp_path


def test_full_guard_creates_settings_json(project_dir: Path) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="\n".join(["4", "c", "c", "c", "c", "c", ""]),
    )
    settings_path = project_dir / ".claude" / "settings.json"
    assert settings_path.exists()
    data = json.loads(settings_path.read_text())
    assert "permissions" in data


def test_guard_settings_json_is_valid_json(project_dir: Path) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="4\nc\nc\nc\nc\nc\n",
    )
    content = (project_dir / ".claude" / "settings.json").read_text()
    data = json.loads(content)
    assert isinstance(data, dict)


def test_plan_creates_config_yml(project_dir: Path, mock_provider: MagicMock) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="4\nc\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    assert (project_dir / ".speclearn" / "config.yml").exists()


def test_plan_saves_role_results_json(project_dir: Path, mock_provider: MagicMock) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="4\nc\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    role_results_path = project_dir / ".speclearn" / "plan" / "role_results.json"
    assert role_results_path.exists()
    data = json.loads(role_results_path.read_text())
    assert isinstance(data, list)


def test_init_blocked_before_plan_cleared(project_dir: Path) -> None:
    result = runner.invoke(app, ["init", "--project-dir", str(project_dir)])
    assert result.exit_code != 0
    assert "plan" in result.output.lower()


def test_full_flow_creates_all_spec_files(
    project_dir: Path, mock_provider: MagicMock
) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="4\nc\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(project_dir)],
            input="y\n",
        )

    spec_dir = project_dir / ".speclearn"
    assert (spec_dir / "PLAN.md").exists()
    assert (spec_dir / "RULES.md").exists()
    phase_files = list((spec_dir / "phases").glob("*.md"))
    assert len(phase_files) == 8


def test_state_json_correct_after_full_flow(
    project_dir: Path, mock_provider: MagicMock
) -> None:
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="4\nc\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        runner.invoke(
            app,
            ["init", "--project-dir", str(project_dir)],
            input="y\n",
        )

    from speclearn.state import load_state

    state = load_state(project_dir / ".speclearn" / "state.json")
    assert state.guard_completed is True
    assert state.plan_cleared is True
    assert state.current_phase == 1
