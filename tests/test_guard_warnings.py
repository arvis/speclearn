from pathlib import Path

from speclearn.commands.guard import check_guard_status, show_guard_warning
from speclearn.state import SpeclearnState, save_state


def test_returns_none_when_guard_complete(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    assert check_guard_status(path, "product") == "none"


def test_product_returns_hard_when_incomplete(tmp_path: Path) -> None:
    assert check_guard_status(tmp_path / "missing.json", "product") == "hard"


def test_portfolio_returns_hard_when_incomplete(tmp_path: Path) -> None:
    assert check_guard_status(tmp_path / "missing.json", "portfolio") == "hard"


def test_learning_returns_soft_when_incomplete(tmp_path: Path) -> None:
    assert check_guard_status(tmp_path / "missing.json", "learning") == "soft"


def test_fun_returns_soft_when_incomplete(tmp_path: Path) -> None:
    assert check_guard_status(tmp_path / "missing.json", "fun") == "soft"


def test_none_returned_for_any_intent_when_guard_complete(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    save_state(SpeclearnState(guard_completed=True), path)
    for intent in ("product", "portfolio", "learning", "fun"):
        assert check_guard_status(path, intent) == "none"  # type: ignore[arg-type]


def test_hard_warning_exact_phrase_returns_true(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "I UNDERSTAND THE RISKS")  # type: ignore[attr-defined]
    assert show_guard_warning("hard", "product") is True


def test_hard_warning_wrong_phrase_returns_false(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "yes")  # type: ignore[attr-defined]
    assert show_guard_warning("hard", "product") is False


def test_hard_warning_lowercase_returns_false(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "i understand the risks")  # type: ignore[attr-defined]
    assert show_guard_warning("hard", "product") is False


def test_hard_warning_with_extra_space_returns_false(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: " I UNDERSTAND THE RISKS")  # type: ignore[attr-defined]
    assert show_guard_warning("hard", "product") is False


def test_soft_warning_accept_returns_true(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "ACCEPT")  # type: ignore[attr-defined]
    assert show_guard_warning("soft", "learning") is True


def test_soft_warning_wrong_input_returns_false(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "ok")  # type: ignore[attr-defined]
    assert show_guard_warning("soft", "fun") is False


def test_soft_warning_lowercase_accept_returns_false(monkeypatch: object) -> None:
    import builtins

    monkeypatch.setattr(builtins, "input", lambda _: "accept")  # type: ignore[attr-defined]
    assert show_guard_warning("soft", "fun") is False
