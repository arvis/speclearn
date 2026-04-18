from pathlib import Path

import pytest

from speclearn.state import (
    SpeclearnState,
    StateError,
    is_guard_complete,
    is_plan_cleared,
    load_state,
    save_state,
)


def test_load_state_missing_file_returns_default(tmp_path: Path) -> None:
    state = load_state(tmp_path / "missing.json")
    assert state.guard_completed is False
    assert state.plan_cleared is False
    assert state.current_phase == 0


def test_load_state_corrupted_json_raises_state_error(tmp_path: Path) -> None:
    f = tmp_path / "state.json"
    f.write_text("{not valid json")
    with pytest.raises(StateError, match="corrupted"):
        load_state(f)


def test_save_and_load_state_roundtrip(tmp_path: Path) -> None:
    state = SpeclearnState(guard_completed=True, plan_cleared=True, current_phase=3)
    path = tmp_path / "state.json"
    save_state(state, path)
    loaded = load_state(path)
    assert loaded.guard_completed is True
    assert loaded.plan_cleared is True
    assert loaded.current_phase == 3


def test_is_guard_complete_false_when_no_file(tmp_path: Path) -> None:
    assert is_guard_complete(tmp_path / "missing.json") is False


def test_is_plan_cleared_false_when_no_file(tmp_path: Path) -> None:
    assert is_plan_cleared(tmp_path / "missing.json") is False


def test_is_guard_complete_true_after_save(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    assert is_guard_complete(path) is True


def test_guard_intent_roundtrip(tmp_path: Path) -> None:
    state = SpeclearnState(guard_completed=True, guard_intent="product")
    path = tmp_path / "state.json"
    save_state(state, path)
    loaded = load_state(path)
    assert loaded.guard_intent == "product"


def test_guard_intent_defaults_to_empty_string(tmp_path: Path) -> None:
    state = load_state(tmp_path / "missing.json")
    assert state.guard_intent == ""


def test_token_usage_roundtrip(tmp_path: Path) -> None:
    state = SpeclearnState(token_usage={"plan": 1200, "init": 4500})
    path = tmp_path / "state.json"
    save_state(state, path)
    loaded = load_state(path)
    assert loaded.token_usage == {"plan": 1200, "init": 4500}
