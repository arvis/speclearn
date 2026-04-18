import pytest

from speclearn.stacks.base import StackError
from speclearn.stacks.fastapi import FastAPIStack


@pytest.fixture
def stack() -> FastAPIStack:
    return FastAPIStack()


def test_phase_count_is_eight(stack: FastAPIStack) -> None:
    assert stack.phase_count == 8


def test_get_phases_returns_eight_phases(stack: FastAPIStack) -> None:
    phases = stack.get_phases()
    assert len(phases) == 8


def test_phases_are_numbered_one_to_eight(stack: FastAPIStack) -> None:
    phases = stack.get_phases()
    numbers = [p.number for p in phases]
    assert numbers == list(range(1, 9))


def test_every_phase_has_owasp_checks(stack: FastAPIStack) -> None:
    for phase in stack.get_phases():
        assert len(phase.owasp_checks) > 0, f"Phase {phase.number} has no OWASP checks"


def test_every_phase_has_done_criteria(stack: FastAPIStack) -> None:
    for phase in stack.get_phases():
        assert len(phase.done_criteria) > 0, f"Phase {phase.number} has no done criteria"


def test_every_phase_has_suggested_prompt(stack: FastAPIStack) -> None:
    for phase in stack.get_phases():
        assert len(phase.suggested_prompt) > 20, f"Phase {phase.number} suggested prompt too short"


def test_get_learn_content_returns_string_for_valid_phase(stack: FastAPIStack) -> None:
    content = stack.get_learn_content(1)
    assert isinstance(content, str)
    assert len(content) > 100


def test_get_learn_content_raises_for_invalid_phase(stack: FastAPIStack) -> None:
    with pytest.raises(StackError, match="phase"):
        stack.get_learn_content(99)


def test_get_learn_content_raises_for_zero_phase(stack: FastAPIStack) -> None:
    with pytest.raises(StackError):
        stack.get_learn_content(0)


def test_get_rules_returns_nonempty_string(stack: FastAPIStack) -> None:
    rules = stack.get_rules()
    assert len(rules) > 200


def test_get_rules_mentions_build_order(stack: FastAPIStack) -> None:
    rules = stack.get_rules()
    assert "Models" in rules
    assert "Schemas" in rules
    assert "Services" in rules


def test_phase_one_is_models(stack: FastAPIStack) -> None:
    phase = stack.get_phases()[0]
    assert "model" in phase.name.lower() or "migration" in phase.name.lower()


def test_phase_six_is_auth(stack: FastAPIStack) -> None:
    phase = stack.get_phases()[5]
    assert "auth" in phase.name.lower() or "security" in phase.name.lower()


def test_phase_four_precedes_phase_five(stack: FastAPIStack) -> None:
    phases = stack.get_phases()
    nums = [p.number for p in phases]
    assert nums.index(4) < nums.index(5)
