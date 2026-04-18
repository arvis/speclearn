# Phase 03 — Guard Command
**Task 1.3 | Tests first. Security gate — extra care.**

---

## Goal

A five-gate wizard that writes `.claude/settings.json` to constrain
Claude Code's permissions. This is the most security-critical output
speclearn produces. A wrong deny list means a gate is open.

---

## Files to create

### `speclearn/guards/gates.py`

```python
from typing import Literal, TypedDict
from speclearn.config import IntentType

SafetyLevel = Literal["strict", "moderate", "minimal"]


class GateRule(TypedDict):
    deny: list[str]
    allow: list[str]
    description: str
    horror_story: str


GATE_RULES: dict[str, GateRule] = {
    "filesystem": {
        "deny": ["rm -rf", "find . -delete", "shutil.rmtree", "os.remove"],
        "allow": [],
        "description": "Prevent destructive filesystem operations",
        "horror_story": "An overnight agent session deleted the entire src/ directory while the developer slept.",
    },
    "git": {
        "deny": ["git push --force", "git push -f", "git rebase", "--no-verify"],
        "allow": ["git add", "git commit", "git status", "git diff", "git log"],
        "description": "Protect git history from force operations",
        "horror_story": "Force-push to main overwrote three teammates' work. No backup existed.",
    },
    "database": {
        "deny": ["alembic upgrade head", "DROP TABLE", "TRUNCATE", "DROP DATABASE"],
        "allow": ["alembic revision", "alembic history", "alembic current"],
        "description": "Humans apply migrations, Claude generates them",
        "horror_story": "Claude ran alembic upgrade head on a production database URI that leaked from .env.",
    },
    "external_services": {
        "deny": [],
        "allow": [],
        "description": "No production credentials on local machine",
        "horror_story": "Real Stripe charges were created during local testing because .env had live API keys.",
    },
    "commit_safety": {
        "deny": [],
        "allow": [],
        "description": "Clean working tree before agentic sessions",
        "horror_story": "Mixed uncommitted changes made it impossible to identify which agent commit broke the build.",
    },
}


def get_safety_level(intent: IntentType) -> SafetyLevel: ...

def build_settings_json(
    gates: dict[str, GateRule],
    intent: IntentType,
) -> dict[str, object]: ...

def update_gitignore(project_dir: Path) -> None: ...
```

**`build_settings_json` output format** (Claude Code `settings.json`):

```json
{
  "permissions": {
    "deny": ["Bash(rm -rf*)", "Bash(git push --force*)"],
    "allow": ["Bash(git add*)", "Bash(git commit*)"]
  }
}
```

Each deny/allow entry wraps the raw string in `Bash(pattern*)`.

**Safety level → gate coverage:**

| Level | Filesystem | Git | Database | External | Commit |
|-------|-----------|-----|----------|----------|--------|
| strict (product/portfolio) | ✓ full | ✓ full | ✓ full | ✓ | ✓ |
| moderate (learning) | ✓ full | ✓ full | softer (no alembic) | ✓ | ✓ |
| minimal (fun) | ✓ full | — | — | — | — |

**`update_gitignore` rules:**
- Adds `.env`, `.env.local`, `.env.*.local` if not already present
- Never duplicates existing entries
- Appends to existing file or creates it

### `speclearn/guards/wizard.py`

```python
from pathlib import Path
from speclearn.config import IntentType


def run_guard_wizard(intent: IntentType, project_dir: Path) -> Path:
    """
    Interactive wizard for 5 gates. Returns path to written settings.json.
    """
    ...
```

Gate loop (for each gate):
1. Print gate name and description with rich Panel
2. Print horror story in a yellow warning box
3. Display deny/allow rules as a rich Table
4. Prompt: `[C]onfirm / [S]kip` (skip only available for moderate/minimal)
5. Strict intent: skip option not shown — gates are mandatory

After all gates:
- Call `build_settings_json`, write to `project_dir / ".claude" / "settings.json"`
- Write `project_dir / ".env.example"` with placeholder structure
- Call `update_gitignore(project_dir)`
- Return path to `settings.json`

### `speclearn/commands/guard.py`

```python
from pathlib import Path
import typer
from speclearn.guards.wizard import run_guard_wizard
from speclearn.state import load_state, save_state, is_guard_complete


def guard(
    project_dir: Path = typer.Option(Path("."), help="Project root directory"),
) -> None:
    ...
```

Behaviour:
- If `is_guard_complete(state_path)` → print warning, ask user to confirm reset before proceeding
- After wizard completes → set `state.guard_completed = True`, `save_state`

Register in `cli.py`:
```python
from speclearn.commands.guard import guard
app.command("guard")(guard)
```

---

## Tests to write

### `tests/test_gates.py`

```python
import json
import pytest
from speclearn.guards.gates import (
    GATE_RULES, SafetyLevel,
    get_safety_level, build_settings_json, update_gitignore,
)


def test_build_settings_json_strict_includes_filesystem_deny():
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("rm -rf" in d for d in deny)


def test_build_settings_json_strict_includes_git_deny():
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("force" in d for d in deny)


def test_build_settings_json_strict_includes_database_deny():
    result = build_settings_json(GATE_RULES, "product")
    deny = result["permissions"]["deny"]
    assert any("TRUNCATE" in d for d in deny)


def test_build_settings_json_minimal_only_filesystem():
    result = build_settings_json(GATE_RULES, "fun")
    deny = result["permissions"]["deny"]
    assert any("rm -rf" in d for d in deny)
    assert not any("force" in d for d in deny)
    assert not any("TRUNCATE" in d for d in deny)


def test_build_settings_json_is_valid_json():
    result = build_settings_json(GATE_RULES, "product")
    serialised = json.dumps(result)
    reparsed = json.loads(serialised)
    assert reparsed == result


def test_build_settings_json_deny_entries_use_bash_prefix():
    result = build_settings_json(GATE_RULES, "product")
    for entry in result["permissions"]["deny"]:
        assert entry.startswith("Bash(")


def test_get_safety_level_product_is_strict():
    assert get_safety_level("product") == "strict"


def test_get_safety_level_portfolio_is_strict():
    assert get_safety_level("portfolio") == "strict"


def test_get_safety_level_learning_is_moderate():
    assert get_safety_level("learning") == "moderate"


def test_get_safety_level_fun_is_minimal():
    assert get_safety_level("fun") == "minimal"


def test_update_gitignore_adds_env_entries(tmp_path):
    update_gitignore(tmp_path)
    content = (tmp_path / ".gitignore").read_text()
    assert ".env" in content
    assert ".env.local" in content


def test_update_gitignore_does_not_duplicate(tmp_path):
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text(".env\n.env.local\n")
    update_gitignore(tmp_path)
    content = gitignore.read_text()
    assert content.count(".env\n") == 1


def test_update_gitignore_appends_to_existing(tmp_path):
    gitignore = tmp_path / ".gitignore"
    gitignore.write_text("__pycache__/\n*.pyc\n")
    update_gitignore(tmp_path)
    content = gitignore.read_text()
    assert "__pycache__/" in content
    assert ".env" in content
```

---

## Suggested opening prompt

```
Read tests/test_gates.py and docs/specs/phase_03_guard_command.md.

Implement speclearn/guards/gates.py:
- GATE_RULES dict with 5 entries
- get_safety_level(intent) → SafetyLevel
- build_settings_json(gates, intent) → dict — deny entries must be
  wrapped as "Bash(pattern*)"
- update_gitignore(project_dir) — never duplicates entries

Run the failing tests first. build_settings_json must produce valid
JSON — test it with json.loads(json.dumps(result)).
```

---

## Done criteria

- [ ] All gate tests pass
- [ ] `build_settings_json` output is valid JSON in all cases
- [ ] Every deny entry uses `Bash(pattern*)` format
- [ ] `update_gitignore` never duplicates entries
- [ ] `settings.json` created in correct location by wizard
- [ ] `.env.example` written with placeholder values only
- [ ] Guard run twice shows warning before overwriting state
- [ ] `state.guard_completed = True` after successful run
- [ ] Ruff and pyright pass

---

## OWASP

- **A05 Security Misconfiguration**: The generated `settings.json` is a security control. A missing deny entry means a gate is open. Review every deny list manually before shipping.
- **A02 Cryptographic Failures**: `.env.example` must contain only placeholders like `SECRET_KEY=your-secret-here`. Reject any real values.
- **A01 Broken Access Control**: Database gate must deny `alembic upgrade head` — autonomous migration execution is an access control failure.

---

## Commit

```
feat(guard): five-gate wizard with settings.json generation
```
