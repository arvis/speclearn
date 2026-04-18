# Phase 07 — Plan Command: Intent Selection
**Task 1.7 | Tests first**

---

## Goal

`speclearn plan` prompts for intent, saves config, checks guard status,
and creates the `.speclearn/` directory structure. No roles run yet —
that is phase 08.

---

## File to create

### `speclearn/commands/plan.py` (partial — intent selection only)

```python
from pathlib import Path
import typer
from speclearn.config import IntentType, SpeclearnConfig, save_config, config_exists
from speclearn.state import load_state, is_guard_complete
from speclearn.commands.guard import check_guard_status, show_guard_warning

INTENT_CHOICES = {
    "1": ("product", "Building something real for users"),
    "2": ("portfolio", "Demonstrating skills to employers"),
    "3": ("learning", "Practicing a new framework or concept"),
    "4": ("fun", "A side project with no stakes"),
}

SPECLEARN_DIR = ".speclearn"


def plan(
    project_dir: Path = typer.Option(Path("."), help="Project root"),
    provider: str = typer.Option("claude", help="LLM provider"),
    stack: str = typer.Option("fastapi", help="Technology stack"),
) -> None:
    ...
```

**Command flow:**

1. Resolve `speclearn_dir = project_dir / SPECLEARN_DIR`
2. If `config_exists(speclearn_dir / "config.yml")` and `is_plan_cleared(speclearn_dir / "state.json")`:
   - Warn: "A cleared plan already exists. Running plan again will override it."
   - Prompt: confirm Y/N — exit if N
3. Check guard status → show warning → exit if not confirmed
4. Display intent menu using rich
5. Read user choice → validate → save as `SpeclearnConfig`
6. Create directory structure:
   ```
   .speclearn/
   ├── config.yml
   ├── plan/
   └── phases/
   ```
7. Save `config.yml`
8. Print confirmation with rich

### Register command in `cli.py`:

```python
from speclearn.commands.plan import plan
app.command("plan")(plan)
```

---

## Tests to write

### `tests/test_plan_intent.py`

```python
import pytest
from pathlib import Path
from typer.testing import CliRunner
from speclearn.cli import app
from speclearn.config import load_config, config_exists
from speclearn.state import SpeclearnState, save_state

runner = CliRunner()


def test_plan_creates_speclearn_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    # Mock intent input to select "4" (fun — no guard required at soft level)
    result = runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert (tmp_path / ".speclearn").exists()


def test_plan_saves_config_yml(tmp_path):
    result = runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert config_exists(tmp_path / ".speclearn" / "config.yml")


def test_plan_saves_correct_intent(tmp_path):
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    config = load_config(tmp_path / ".speclearn" / "config.yml")
    assert config.intent == "fun"


def test_plan_product_without_guard_shows_hard_warning(tmp_path):
    result = runner.invoke(
        app, ["plan", "--project-dir", str(tmp_path)],
        input="1\nno\n",  # choose product, then refuse hard warning
    )
    assert result.exit_code != 0 or "RISKS" in result.output


def test_plan_with_cleared_plan_warns_before_override(tmp_path):
    # Set up existing cleared plan state
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    save_state(
        SpeclearnState(guard_completed=True, plan_cleared=True),
        spec_dir / "state.json",
    )
    result = runner.invoke(
        app, ["plan", "--project-dir", str(tmp_path)],
        input="N\n",  # refuse override
    )
    assert "already exists" in result.output.lower() or result.exit_code != 0


def test_plan_creates_plan_subdirectory(tmp_path):
    runner.invoke(app, ["plan", "--project-dir", str(tmp_path)], input="4\nACCEPT\n")
    assert (tmp_path / ".speclearn" / "plan").exists()


def test_invalid_intent_choice_handled_gracefully(tmp_path):
    result = runner.invoke(
        app, ["plan", "--project-dir", str(tmp_path)],
        input="99\n4\nACCEPT\n",  # invalid then valid
    )
    # Should not crash — should re-prompt or exit cleanly
    assert "Traceback" not in result.output
```

---

## Suggested opening prompt

```
Read tests/test_plan_intent.py and docs/specs/phase_07_plan_intent.md.

Implement the plan command in speclearn/commands/plan.py — intent
selection and directory creation only. No roles yet.

Flow:
1. Check if cleared plan exists → warn before override
2. Check guard status → show warning
3. Rich intent menu (4 options)
4. Validate choice — re-prompt on invalid input, don't crash
5. Save config.yml
6. Create .speclearn/plan/ and .speclearn/phases/ directories

Register it in cli.py.
Run failing tests first.
```

---

## Done criteria

- [ ] All intent tests pass
- [ ] `.speclearn/config.yml` written with correct intent
- [ ] `.speclearn/plan/` and `.speclearn/phases/` directories created
- [ ] Cleared plan warning shown before override
- [ ] Guard warning wired up for product/portfolio intents
- [ ] Invalid intent input handled without crash
- [ ] Ruff and pyright pass

---

## OWASP

- **A05 Security Misconfiguration**: `config.yml` created here — must only contain intent/stack/provider/flags. Verify no secrets in the file after creation.

---

## Commit

```
feat(plan): plan command intent selection and directory initialisation
```
