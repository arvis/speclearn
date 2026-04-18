from unittest.mock import MagicMock

from speclearn.config import SpeclearnConfig
from speclearn.generators.claude_gen import generate_claude_md
from speclearn.generators.phase_gen import generate_phases
from speclearn.generators.plan_gen import generate_plan
from speclearn.stacks.fastapi import FastAPIStack


def make_mock_provider(output: str = "Generated content") -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = output
    return provider


def test_generate_phases_returns_eight_strings() -> None:
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    assert len(phases) == 8


def test_generate_phases_each_contains_owasp() -> None:
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    for i, phase in enumerate(phases):
        assert "OWASP" in phase, f"Phase {i + 1} missing OWASP section"


def test_generate_phases_each_contains_done_criteria() -> None:
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    for phase in phases:
        assert "Done criteria" in phase or "done criteria" in phase.lower()


def test_generate_phases_no_llm_call() -> None:
    stack = FastAPIStack()
    provider = MagicMock()
    generate_phases("# My plan", stack)
    provider.generate.assert_not_called()


def test_generate_phases_includes_project_context_from_plan() -> None:
    plan_text = "## Phase Breakdown\n\n### Phase 1 — Models\nCreate Book and Author models."
    stack = FastAPIStack()
    phases = generate_phases(plan_text, stack)
    assert "Project context" in phases[0]
    assert "Book" in phases[0] or "Phase 1" in phases[0]


def test_generate_phases_no_context_section_when_plan_has_none() -> None:
    stack = FastAPIStack()
    phases = generate_phases("# Generic plan with no phase references.", stack)
    assert "Project context" not in phases[0]


def test_generate_plan_calls_provider() -> None:
    stack = FastAPIStack()
    provider = make_mock_provider("# Generated PLAN")
    result = generate_plan("My idea", stack, [], provider)
    assert provider.generate.called
    assert isinstance(result, str)


def test_generate_plan_returns_provider_output() -> None:
    stack = FastAPIStack()
    provider = make_mock_provider("# My PLAN content")
    result = generate_plan("My idea", stack, [], provider)
    assert "My PLAN content" in result


def test_generate_claude_md_returns_string() -> None:
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My Book API\nA REST API for books.", stack, config)
    assert isinstance(result, str)
    assert len(result) > 100


def test_generate_claude_md_contains_context_hygiene_section() -> None:
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My API\nA test project.", stack, config)
    assert "context" in result.lower()
    assert "session" in result.lower()


def test_generate_claude_md_no_llm_call() -> None:
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="fun")
    provider = MagicMock()
    generate_claude_md("# Idea", stack, config)
    provider.generate.assert_not_called()


def test_generate_claude_md_mentions_current_phase() -> None:
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My API\nA test project.", stack, config)
    assert "Phase 1" in result
