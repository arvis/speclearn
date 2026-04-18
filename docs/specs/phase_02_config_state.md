# Phase 02 — Config and State
**Task 1.2 | Tests first**

---

## Goal

Typed, testable config and state management. Clean errors on bad input.
No raw dict access elsewhere in the codebase — always go through these
two modules.

---

## Files to create

### `speclearn/config.py`

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

IntentType = Literal["product", "portfolio", "learning", "fun"]
StackType = Literal["fastapi", "django"]
ProviderType = Literal["claude", "ollama"]

CURRENT_SCHEMA_VERSION = 1


@dataclass
class SpeclearnConfig:
    stack: StackType
    provider: ProviderType
    intent: IntentType
    learn_mode: bool = False
    lean_mode: bool = False
    schema_version: int = CURRENT_SCHEMA_VERSION


class ConfigError(Exception):
    pass


def load_config(path: Path) -> SpeclearnConfig: ...
def save_config(config: SpeclearnConfig, path: Path) -> None: ...
def config_exists(path: Path) -> bool: ...
```

**Behaviour:**
- `load_config` raises `ConfigError("Config file not found: {path}. Run speclearn init.")` if missing
- `load_config` raises `ConfigError("Schema version mismatch. Run speclearn init to regenerate.")` on version mismatch
- `save_config` creates parent directories — never assumes they exist
- `config_exists` never raises — returns bool only

### `speclearn/state.py`

```python
from dataclasses import dataclass, field
from pathlib import Path
import json


@dataclass
class SpeclearnState:
    current_phase: int = 0
    completed_phases: list[int] = field(default_factory=list)
    guard_completed: bool = False
    plan_cleared: bool = False
    token_usage: dict[str, int] = field(default_factory=dict)


class StateError(Exception):
    pass


def load_state(path: Path) -> SpeclearnState: ...
def save_state(state: SpeclearnState, path: Path) -> None: ...
def is_guard_complete(path: Path) -> bool: ...
def is_plan_cleared(path: Path) -> bool: ...
```

**Behaviour:**
- `load_state` on **missing** file → returns fresh `SpeclearnState()`, does not raise
- `load_state` on **corrupted** JSON → raises `StateError("State file corrupted: {detail}. Delete .speclearn/state.json to reset.")`
- `is_guard_complete` and `is_plan_cleared` → return `False` if file missing, never raise

---

## Tests to write

### `tests/test_config.py`

```python
import pytest
from pathlib import Path
from speclearn.config import (
    SpeclearnConfig, ConfigError,
    load_config, save_config, config_exists,
    CURRENT_SCHEMA_VERSION,
)


def test_load_config_missing_file_raises_config_error(tmp_path):
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "missing.yml")


def test_load_config_wrong_schema_version_raises_with_hint(tmp_path):
    f = tmp_path / "config.yml"
    f.write_text(f"schema_version: 99\nstack: fastapi\nprovider: claude\nintent: product\n")
    with pytest.raises(ConfigError, match="speclearn init"):
        load_config(f)


def test_save_and_load_roundtrip(tmp_path):
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    path = tmp_path / "config.yml"
    save_config(config, path)
    loaded = load_config(path)
    assert loaded == config


def test_config_exists_false_when_missing(tmp_path):
    assert config_exists(tmp_path / "nope.yml") is False


def test_config_exists_true_when_present(tmp_path):
    f = tmp_path / "config.yml"
    f.write_text("")
    assert config_exists(f) is True


def test_save_config_creates_parent_directories(tmp_path):
    path = tmp_path / "deep" / "nested" / "config.yml"
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="fun")
    save_config(config, path)
    assert path.exists()


def test_learn_mode_and_lean_mode_roundtrip(tmp_path):
    config = SpeclearnConfig(
        stack="fastapi", provider="claude", intent="learning",
        learn_mode=True, lean_mode=False,
    )
    path = tmp_path / "config.yml"
    save_config(config, path)
    loaded = load_config(path)
    assert loaded.learn_mode is True
    assert loaded.lean_mode is False
```

### `tests/test_state.py`

```python
import pytest
from pathlib import Path
from speclearn.state import (
    SpeclearnState, StateError,
    load_state, save_state, is_guard_complete, is_plan_cleared,
)


def test_load_state_missing_file_returns_default(tmp_path):
    state = load_state(tmp_path / "missing.json")
    assert state.guard_completed is False
    assert state.plan_cleared is False
    assert state.current_phase == 0


def test_load_state_corrupted_json_raises_state_error(tmp_path):
    f = tmp_path / "state.json"
    f.write_text("{not valid json")
    with pytest.raises(StateError, match="corrupted"):
        load_state(f)


def test_save_and_load_state_roundtrip(tmp_path):
    state = SpeclearnState(guard_completed=True, plan_cleared=True, current_phase=3)
    path = tmp_path / "state.json"
    save_state(state, path)
    loaded = load_state(path)
    assert loaded.guard_completed is True
    assert loaded.plan_cleared is True
    assert loaded.current_phase == 3


def test_is_guard_complete_false_when_no_file(tmp_path):
    assert is_guard_complete(tmp_path / "missing.json") is False


def test_is_plan_cleared_false_when_no_file(tmp_path):
    assert is_plan_cleared(tmp_path / "missing.json") is False


def test_is_guard_complete_true_after_save(tmp_path):
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    assert is_guard_complete(path) is True


def test_token_usage_roundtrip(tmp_path):
    state = SpeclearnState(token_usage={"plan": 1200, "init": 4500})
    path = tmp_path / "state.json"
    save_state(state, path)
    loaded = load_state(path)
    assert loaded.token_usage == {"plan": 1200, "init": 4500}
```

---

## Suggested opening prompt

```
Read tests/test_config.py and tests/test_state.py.

Implement speclearn/config.py and speclearn/state.py so those tests pass.

Rules:
- Use dataclasses, not dicts
- Raise ConfigError and StateError (never bare Exception or ValueError)
- Error messages must include actionable hints
- load_state on missing file returns SpeclearnState() — does not raise
- save_config/save_state create parent dirs via path.parent.mkdir(parents=True, exist_ok=True)

Run the failing tests first to confirm they fail, then implement.
```

---

## Done criteria

- [ ] All config and state tests pass
- [ ] `ConfigError` and `StateError` raised — never bare `Exception`
- [ ] Every error message contains an actionable hint
- [ ] `load_state` on missing file returns default — does not raise
- [ ] `save_*` functions create parent directories
- [ ] `is_guard_complete` and `is_plan_cleared` never raise
- [ ] Ruff and pyright pass

---

## OWASP

- **A05 Security Misconfiguration**: `config.yml` stores only stack/intent/flags — never API keys, passwords, or credentials. Reject any PR that adds secret fields to `SpeclearnConfig`.
- **A02 Cryptographic Failures (future risk)**: `state.json` must not cache API responses or tokens. `token_usage` stores counts only, never content.

---

## Commit

```
feat(config): typed config and state management with dataclasses
```
