# Phase 08 — Plan Command: Role System
**Task 1.8 | Tests first. This is the core product feature.**

---

## Goal

Five planning roles interrogate the developer's idea before any code
is written. Blocked roles cannot be bypassed. Challenged roles
re-evaluate after the developer responds. Results are saved. Plan is
only cleared after all required roles pass.

---

## Files to create

### `speclearn/roles/base.py`

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Literal
from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider

Verdict = Literal["cleared", "challenged", "blocked"]


@dataclass
class RoleResult:
    role_name: str
    verdict: Verdict
    questions_asked: list[str] = field(default_factory=list)
    answers_received: list[str] = field(default_factory=list)
    summary: str = ""
    concerns: list[str] = field(default_factory=list)


class BaseRole(ABC):
    name: str
    description: str
    intent_applicability: list[IntentType]

    @abstractmethod
    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],
        provider: BaseProvider,
    ) -> RoleResult: ...
```

### `speclearn/roles/researcher.py`

```python
from speclearn.roles.base import BaseRole, RoleResult
from speclearn.providers.base import BaseProvider

class ResearcherRole(BaseRole):
    name = "Researcher"
    description = "Checks for existing solutions and competitive landscape"
    intent_applicability = ["product"]
    ...
```

Researcher verdict logic (from LLM response):
- **cleared**: developer can articulate clear differentiation from existing tools
- **challenged**: partial differentiation — developer must explain further
- **blocked**: idea duplicates an existing well-known tool with no stated differentiation

### `speclearn/roles/pm.py`

PM role questions (all required for product intent):
1. Who is the primary user?
2. What does success look like in 3 months?
3. What are you explicitly NOT building?
4. What is the simplest version that delivers value?

Verdict logic:
- **blocked**: scope is undefined or unbounded ("users" not "X type of user")
- **challenged**: partially scoped — missing one of the above
- **cleared**: all four questions answered concretely

### `speclearn/roles/devil.py`

Devil's Advocate questions:
1. Why would someone use this instead of an existing solution?
2. What is the most likely way this fails in the first month?
3. What is your most confident assumption that could be wrong?

Verdict logic:
- **blocked**: developer cannot defend a core assumption when challenged
- **challenged**: weak answer to one question
- **cleared**: all three defended with concrete reasoning

### `speclearn/roles/architect.py`

Architect questions:
1. What is the hardest technical problem in this project?
2. What external integrations carry the most risk?
3. What decisions will be hardest to reverse after Phase 1?
4. What are the known unknowns?

Learning mode tone: softer — "What do you want to learn from this
technically?" replaces feasibility gate language.

Verdict logic:
- **blocked**: critical unknown that makes the project not buildable as stated
- **challenged**: risky decision not acknowledged
- **cleared**: knowns and unknowns identified; risks acknowledged

### `speclearn/roles/security.py`

Security questions:
1. What data does this system store, and who owns it?
2. What is the impact if this data is breached?
3. Where are the trust boundaries?
4. Are there any compliance requirements?

Runs for all intents except `fun`. Verdict logic:
- **blocked**: personal/financial data with no stated security plan
- **challenged**: unclear trust boundaries or incomplete data inventory
- **cleared**: all four answered with appropriate depth

### `speclearn/roles/portfolio.py`

Detection patterns (never blocks — always clears with optional warning):

```python
GENERIC_PATTERNS = [
    "todo app", "todo list", "task manager",
    "blog", "blog platform",
    "crud api", "rest api",
    "social media", "twitter clone", "instagram clone",
    "weather app", "url shortener",
    "e-commerce", "shopping cart",
    "chat app",
]
```

Verdict always `"cleared"` — but sets `concerns` list with:
- Genericness score (0-10)
- Suggested differentiators if score ≥ 5
- "Your git history and commit messages matter as much as the code."

Runs **before** other roles for portfolio intent.

### Role matrix

```python
from speclearn.roles.researcher import ResearcherRole
from speclearn.roles.pm import PMRole
from speclearn.roles.devil import DevilRole
from speclearn.roles.architect import ArchitectRole
from speclearn.roles.security import SecurityRole
from speclearn.roles.portfolio import PortfolioRole

ROLE_MATRIX: dict[str, list[type[BaseRole]]] = {
    "product":   [ResearcherRole, PMRole, DevilRole, ArchitectRole, SecurityRole],
    "portfolio": [PortfolioRole, PMRole, DevilRole, ArchitectRole],
    "learning":  [ArchitectRole, SecurityRole],
    "fun":       [ArchitectRole],
}
```

### `speclearn/commands/plan.py` (complete — adds role orchestration)

Role loop:

```python
for RoleClass in roles:
    role = RoleClass()
    while True:
        result = role.run(idea_text, previous_results, provider)
        display_role_result(result)  # rich output

        if result.verdict == "cleared":
            break
        elif result.verdict == "challenged":
            response = prompt_user_response(role.name)
            idea_text = idea_text + f"\n\n## Response to {role.name}\n{response}"
            # loop — role re-evaluates with updated idea_text
        elif result.verdict == "blocked":
            response = prompt_user_revise_idea(role.name, result.concerns)
            idea_text = idea_text + f"\n\n## Revised idea after {role.name}\n{response}"
            # loop — role re-evaluates with revised idea
```

After all roles clear:
- Save `role_results.json` to `.speclearn/plan/`
- Save `cleared.json` with timestamp
- Set `state.plan_cleared = True`
- Print: "Plan cleared. Run `speclearn init` to generate your spec."

---

## Tests to write

### `tests/test_roles.py`

```python
import pytest
from unittest.mock import MagicMock, patch
from speclearn.roles.base import RoleResult
from speclearn.roles.portfolio import PortfolioRole
from speclearn.roles.pm import PMRole


def make_mock_provider(verdict_text: str) -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = verdict_text
    return provider


def test_portfolio_role_always_clears():
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run("A todo app", [], provider)
    assert result.verdict == "cleared"


def test_portfolio_detects_generic_pattern():
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run("I want to build a todo app", [], provider)
    assert len(result.concerns) > 0
    assert any("generic" in c.lower() or "todo" in c.lower() for c in result.concerns)


def test_portfolio_does_not_flag_unique_idea():
    role = PortfolioRole()
    provider = make_mock_provider("cleared")
    result = role.run(
        "A ML pipeline for detecting code smells in Rust codebases", [], provider
    )
    # May have low or no concerns — should not be heavily penalised
    assert result.verdict == "cleared"


def test_role_result_dataclass_defaults():
    result = RoleResult(role_name="Test", verdict="cleared")
    assert result.questions_asked == []
    assert result.concerns == []
    assert result.summary == ""


def test_role_matrix_product_has_five_roles():
    from speclearn.commands.plan import ROLE_MATRIX
    assert len(ROLE_MATRIX["product"]) == 5


def test_role_matrix_fun_has_one_role():
    from speclearn.commands.plan import ROLE_MATRIX
    assert len(ROLE_MATRIX["fun"]) == 1


def test_role_matrix_learning_skips_researcher_and_pm():
    from speclearn.commands.plan import ROLE_MATRIX
    from speclearn.roles.researcher import ResearcherRole
    from speclearn.roles.pm import PMRole
    learning_roles = ROLE_MATRIX["learning"]
    role_types = [type(r) for r in [RClass() for RClass in learning_roles]]
    assert ResearcherRole not in [type(r) for r in [RClass() for RClass in learning_roles]]
    assert PMRole not in [type(r) for r in [RClass() for RClass in learning_roles]]


def test_security_role_skipped_for_fun():
    from speclearn.commands.plan import ROLE_MATRIX
    from speclearn.roles.security import SecurityRole
    fun_roles = ROLE_MATRIX["fun"]
    assert SecurityRole not in fun_roles


def test_role_results_saved_to_json(tmp_path):
    import json
    results_path = tmp_path / "role_results.json"
    results = [RoleResult(role_name="Researcher", verdict="cleared", summary="OK")]
    # save_role_results is a helper in commands/plan.py
    from speclearn.commands.plan import save_role_results
    save_role_results(results, results_path)
    data = json.loads(results_path.read_text())
    assert len(data) == 1
    assert data[0]["role_name"] == "Researcher"
```

---

## Suggested opening prompt

```
Read tests/test_roles.py and docs/specs/phase_08_role_system.md.

Implement the role system in this order:
1. speclearn/roles/base.py — BaseRole ABC and RoleResult dataclass
2. speclearn/roles/portfolio.py — detection-only, always clears
3. speclearn/roles/pm.py, researcher.py, devil.py, architect.py, security.py
4. ROLE_MATRIX in speclearn/commands/plan.py
5. Role orchestration loop in the plan command
6. save_role_results() helper

PortfolioRole must always return verdict="cleared" — it warns, never blocks.
All LLM calls are through the provider — no direct API calls in roles.

Run failing tests first.
```

---

## Done criteria

- [ ] All role tests pass
- [ ] `PortfolioRole` always returns `"cleared"`
- [ ] Generic pattern detection works for common patterns
- [ ] `ROLE_MATRIX` has correct role counts per intent
- [ ] `SecurityRole` excluded from `"fun"` intent
- [ ] `ResearcherRole` and `PMRole` excluded from `"learning"` intent
- [ ] Blocked role loops until idea is revised — cannot be skipped
- [ ] `role_results.json` saved to `.speclearn/plan/`
- [ ] `state.plan_cleared = True` after all roles clear
- [ ] Ruff and pyright pass

---

## OWASP

- **A01 Broken Access Control**: Blocked role must not allow bypass. The loop must only exit on `"cleared"` — never on timeout or empty input.
- **A03 Injection**: Idea text passed to LLM as data, not as a prompt template variable that could escape its context. Use `{idea_text}` in f-string prompts with no eval or exec.

---

## Commit

```
feat(plan): role system with five roles and plan clearance gate
```
