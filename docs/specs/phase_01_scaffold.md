# Phase 01 — Project Scaffold
**Task 1.1 | Tests first**

---

## Goal

Working project structure with uv. CLI loads without error. Unknown
commands fail gracefully. No code beyond the bare app registration.

---

## Setup commands

```bash
uv init speclearn
cd speclearn
uv add typer rich httpx pyyaml jinja2
uv add --dev pytest pytest-cov ruff pyright pre-commit
uv run pre-commit install
```

---

## Files to create

### `pyproject.toml`

Required sections:

```toml
[project]
name = "speclearn"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["typer", "rich", "httpx", "pyyaml", "jinja2"]

[project.scripts]
speclearn = "speclearn.cli:app"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]

[tool.pyright]
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
```

### `.pre-commit-config.yaml`

```yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
```

### `speclearn/__init__.py`

Empty file — no imports, no version string.

### `speclearn/cli.py`

```python
import typer

app = typer.Typer(
    name="speclearn",
    help="Teach developers to work with AI agents safely.",
    no_args_is_help=True,
)

if __name__ == "__main__":
    app()
```

No commands registered yet. `no_args_is_help=True` handles the zero-args
case without a custom callback.

### `tests/__init__.py`

Empty file.

### `tests/test_cli.py`

Unhappy path first:

```python
from typer.testing import CliRunner
from speclearn.cli import app

runner = CliRunner()


def test_unknown_command_exits_nonzero():
    result = runner.invoke(app, ["unknowncommand"])
    assert result.exit_code != 0


def test_unknown_command_shows_message_not_traceback():
    result = runner.invoke(app, ["unknowncommand"])
    assert "Traceback" not in result.output


def test_no_args_exits_zero():
    result = runner.invoke(app, [])
    assert result.exit_code == 0


def test_no_args_shows_help_not_traceback():
    result = runner.invoke(app, [])
    assert "Traceback" not in result.output
    assert "speclearn" in result.output.lower()


def test_help_flag_exits_zero():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
```

---

## Suggested opening prompt

```
Read pyproject.toml and tests/test_cli.py.

Create speclearn/__init__.py (empty) and speclearn/cli.py with a bare
typer app — no_args_is_help=True, no commands registered yet.

Run the tests first to confirm they fail, then implement until they pass.
Do not add any commands in this phase.
```

---

## Done criteria

- [ ] `uv run pytest` — all 5 tests pass
- [ ] `uv run ruff check .` — zero warnings
- [ ] `uv run pyright` — zero errors
- [ ] `uv run speclearn --help` — shows help, no traceback
- [ ] `uv run speclearn unknowncommand` — exits non-zero, no traceback
- [ ] Pre-commit hooks installed and passing on a test commit

---

## OWASP

No user input, no network, no storage. No OWASP checks apply.

---

## Commit

```
feat(scaffold): project structure, empty CLI, basic tests
```
