# Phase 12 — Integration Tests and README
**Task 1.12 | Tests first for integration. README last.**

---

## Goal

Full guard → plan → init flow tested end-to-end with mocked LLM
responses. State transitions verified at each step. README explains
what speclearn teaches, not just what it does.

---

## Integration tests

### `tests/test_integration.py`

The full flow with mocked LLM and simulated user input:

```python
import json
import pytest
from pathlib import Path
from typer.testing import CliRunner
from unittest.mock import patch, MagicMock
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
def mock_provider():
    provider = MagicMock()
    provider.generate.return_value = MOCK_LLM_PLAN
    provider.estimate_tokens.return_value = 500
    return provider


@pytest.fixture
def project_dir(tmp_path):
    # Create minimal idea file
    (tmp_path / "idea.md").write_text(
        "# My API\nA simple REST API for tracking books."
    )
    return tmp_path


def test_full_guard_creates_settings_json(project_dir):
    result = runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="\n".join(["c", "c", "c", "c", "c", ""]),  # confirm all 5 gates
    )
    settings_path = project_dir / ".claude" / "settings.json"
    assert settings_path.exists()
    data = json.loads(settings_path.read_text())
    assert "permissions" in data


def test_guard_settings_json_is_valid_json(project_dir):
    runner.invoke(
        app,
        ["guard", "--project-dir", str(project_dir)],
        input="c\nc\nc\nc\nc\n",
    )
    content = (project_dir / ".claude" / "settings.json").read_text()
    data = json.loads(content)  # must not raise
    assert isinstance(data, dict)


def test_plan_creates_config_yml(project_dir, mock_provider):
    # Guard first
    runner.invoke(
        app, ["guard", "--project-dir", str(project_dir)],
        input="c\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        result = runner.invoke(
            app, ["plan", "--project-dir", str(project_dir)],
            input="4\n",  # fun intent — no guard warning
        )
    assert (project_dir / ".speclearn" / "config.yml").exists()


def test_plan_saves_role_results_json(project_dir, mock_provider):
    runner.invoke(
        app, ["guard", "--project-dir", str(project_dir)],
        input="c\nc\nc\nc\nc\n",
    )
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app, ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    role_results_path = project_dir / ".speclearn" / "plan" / "role_results.json"
    assert role_results_path.exists()
    data = json.loads(role_results_path.read_text())
    assert isinstance(data, list)


def test_init_blocked_before_plan_cleared(project_dir):
    result = runner.invoke(
        app, ["init", "--project-dir", str(project_dir)]
    )
    assert result.exit_code != 0
    assert "plan" in result.output.lower()


def test_full_flow_creates_all_spec_files(project_dir, mock_provider):
    # Guard
    runner.invoke(
        app, ["guard", "--project-dir", str(project_dir)],
        input="c\nc\nc\nc\nc\n",
    )
    # Plan
    with patch("speclearn.commands.plan.get_provider", return_value=mock_provider):
        runner.invoke(
            app, ["plan", "--project-dir", str(project_dir)],
            input="4\n",
        )
    # Init
    with patch("speclearn.commands.init.get_provider", return_value=mock_provider):
        with patch("speclearn.generators.plan_gen.generate_plan", return_value=MOCK_LLM_PLAN):
            with patch("speclearn.generators.rules_gen.generate_rules", return_value=MOCK_LLM_RULES):
                runner.invoke(
                    app, ["init", "--project-dir", str(project_dir)],
                    input="y\n",
                )

    spec_dir = project_dir / ".speclearn"
    assert (spec_dir / "PLAN.md").exists()
    assert (spec_dir / "RULES.md").exists()
    phase_files = list((spec_dir / "phases").glob("*.md"))
    assert len(phase_files) == 8


def test_state_json_correct_after_full_flow(project_dir, mock_provider):
    # Run full flow as above...
    # Then verify state
    from speclearn.state import load_state
    state = load_state(project_dir / ".speclearn" / "state.json")
    assert state.guard_completed is True
    assert state.plan_cleared is True
    assert state.current_phase == 1
```

---

## README.md

Sections (in order):

### What speclearn teaches

Lead with the teaching, not the tool. What the developer learns by
using speclearn:

1. Research before building (competitive landscape, not invented here)
2. Plan and scope clearly (who, what success, what NOT building)
3. Defend your assumptions before you invest in them
4. Set boundaries for AI agents — structure, not just trust
5. Phase discipline: right order, OWASP per phase, commit at boundaries
6. Context window hygiene: when to start fresh, how to re-anchor

### Why this exists — the horror stories

Short, real-sounding incidents (not fabricated, clearly illustrative):
- "An overnight agent session wiped src/ while the developer slept."
- "Production database migrated by Claude without human review."
- "Real Stripe charges created during local testing."

One sentence each. No embellishment.

### Quick start

```bash
pip install speclearn  # TODO: replace with uv/pipx when published

# In your project directory:
speclearn guard    # Set agent boundaries (5 minutes)
speclearn plan     # Plan your project with 5 reviewer roles
speclearn init     # Generate your spec files
```

### Command reference

| Command | What it does |
|---------|-------------|
| `speclearn guard` | Sets up Claude Code permission gates |
| `speclearn plan` | Multi-role planning session, clears your spec |
| `speclearn init` | Generates PLAN.md, RULES.md, and phase files |

### Contributing

- Open an issue before a PR
- Tests first, unhappy path first — PRs without tests are not merged
- `uv run pytest` must pass — no exceptions
- `uv run ruff check .` and `uv run pyright` must pass

---

## Suggested opening prompt

```
Read tests/test_integration.py and docs/specs/phase_12_integration_tests.md.

Write integration tests that run the full guard → plan → init flow 
using CliRunner, mocked LLM provider, and tmp_path fixtures.

After tests pass, write README.md. Lead with what speclearn teaches, 
not a feature list. Keep the horror stories to one sentence each — 
illustrative, not sensational.
```

---

## Done criteria

- [ ] All integration tests pass with mocked LLM
- [ ] `settings.json` created by guard parses as valid JSON in tests
- [ ] `role_results.json` exists after plan
- [ ] `init` blocked before `plan_cleared` — verified in test
- [ ] All 8 phase files exist after full flow
- [ ] `state.json` has correct values at each step
- [ ] README.md leads with teaching outcomes, not feature list
- [ ] README quick start works on a fresh checkout
- [ ] Ruff and pyright pass

---

## OWASP

- **A09 Security Logging Failures**: Integration tests must not log API keys, prompt content, or LLM responses to stdout. Verify no sensitive values appear in test output.

---

## Commit

```
feat(tests): end-to-end integration tests and README
```
