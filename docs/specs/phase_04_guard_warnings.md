# Phase 04 — Guard Skip Warnings
**Task 1.4 | Tests first**

---

## Goal

Every speclearn command checks guard status on startup. The warning
never silences permanently for product/portfolio intent. The hard
warning phrase must match exactly — no trimming, no case folding.

---

## What to add

### `speclearn/commands/guard.py` — add two functions

```python
from typing import Literal
from speclearn.config import IntentType
from pathlib import Path

WarningLevel = Literal["none", "soft", "hard"]

SOFT_CONFIRM_PHRASE = "ACCEPT"
HARD_CONFIRM_PHRASE = "I UNDERSTAND THE RISKS"


def check_guard_status(state_path: Path, intent: IntentType) -> WarningLevel:
    """
    Returns 'none' if guard complete, 'soft' for fun/learning,
    'hard' for product/portfolio.
    """
    ...


def show_guard_warning(level: WarningLevel, intent: IntentType) -> bool:
    """
    Displays the appropriate warning and prompts for confirmation.
    Returns True only if the user typed the exact confirmation phrase.
    """
    ...
```

**Soft warning text** (fun/learning):

```
⚠ You skipped speclearn guard.

This means Claude Code has unrestricted access to:
  - Your entire filesystem
  - Git (including force push)
  - Any database connection in your .env
  - External APIs with real credentials

For a learning project this may be fine.
Type ACCEPT to continue, or run: speclearn guard
```

Returns `True` only if user types `"ACCEPT"` — exact match, no stripping.

**Hard warning text** (product/portfolio):

```
⛔ speclearn guard has not been run.

For a product project this is not recommended.
Real incidents that happened without gates:
  - Repo wiped by overnight agentic session
  - Production database migrated incorrectly
  - Real payment API called during testing

You can continue but you accept full responsibility
for any data loss or irreversible actions.

Type: I UNDERSTAND THE RISKS to continue anyway
Or run: speclearn guard (5 minutes)
```

Returns `True` only if user types `"I UNDERSTAND THE RISKS"` — case-sensitive,
exact match, no stripping.

### Wire into commands

All meaningful commands call this at startup, after loading config:

```python
level = check_guard_status(state_path, config.intent)
if level != "none":
    if not show_guard_warning(level, config.intent):
        raise typer.Exit(1)
```

This pattern goes in `plan` and `init` commands (added in later phases).

---

## Tests to write

### `tests/test_guard_warnings.py`

```python
import pytest
from pathlib import Path
from speclearn.state import SpeclearnState, save_state
from speclearn.commands.guard import (
    check_guard_status, show_guard_warning, WarningLevel,
)


# --- check_guard_status ---

def test_returns_none_when_guard_complete(tmp_path):
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    assert check_guard_status(path, "product") == "none"


def test_product_returns_hard_when_incomplete(tmp_path):
    assert check_guard_status(tmp_path / "missing.json", "product") == "hard"


def test_portfolio_returns_hard_when_incomplete(tmp_path):
    assert check_guard_status(tmp_path / "missing.json", "portfolio") == "hard"


def test_learning_returns_soft_when_incomplete(tmp_path):
    assert check_guard_status(tmp_path / "missing.json", "learning") == "soft"


def test_fun_returns_soft_when_incomplete(tmp_path):
    assert check_guard_status(tmp_path / "missing.json", "fun") == "soft"


def test_none_returned_for_any_intent_when_guard_complete(tmp_path):
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    for intent in ("product", "portfolio", "learning", "fun"):
        assert check_guard_status(path, intent) == "none"  # type: ignore[arg-type]


# --- show_guard_warning ---

def test_hard_warning_exact_phrase_returns_true(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "I UNDERSTAND THE RISKS")
    assert show_guard_warning("hard", "product") is True


def test_hard_warning_wrong_phrase_returns_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "yes")
    assert show_guard_warning("hard", "product") is False


def test_hard_warning_lowercase_returns_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "i understand the risks")
    assert show_guard_warning("hard", "product") is False


def test_hard_warning_with_extra_space_returns_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: " I UNDERSTAND THE RISKS")
    assert show_guard_warning("hard", "product") is False


def test_soft_warning_accept_returns_true(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "ACCEPT")
    assert show_guard_warning("soft", "learning") is True


def test_soft_warning_wrong_input_returns_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "ok")
    assert show_guard_warning("soft", "fun") is False


def test_soft_warning_lowercase_accept_returns_false(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "accept")
    assert show_guard_warning("soft", "fun") is False
```

---

## Suggested opening prompt

```
Read tests/test_guard_warnings.py and docs/specs/phase_04_guard_warnings.md.

Add check_guard_status() and show_guard_warning() to
speclearn/commands/guard.py.

Critical: phrase matching is exact — no .strip(), no .lower().
"I UNDERSTAND THE RISKS" must not match " I UNDERSTAND THE RISKS".

Run failing tests first, then implement.
```

---

## Done criteria

- [ ] All warning tests pass
- [ ] Hard warning rejects any input that isn't the exact phrase
- [ ] Soft warning rejects any input that isn't "ACCEPT"
- [ ] Leading/trailing spaces cause rejection
- [ ] Case differences cause rejection
- [ ] `check_guard_status` returns `"none"` for any intent when guard complete
- [ ] Ruff and pyright pass

---

## OWASP

Confirmation phrase check is UI flow only. No data storage, no network.

---

## Commit

```
feat(guard): intent-aware guard skip warnings with exact phrase confirmation
```
