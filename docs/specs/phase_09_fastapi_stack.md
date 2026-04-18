# Phase 09 — FastAPI Stack Definition
**Task 1.9 | Tests first**

---

## Goal

The FastAPI stack defines the 8-phase build order, OWASP gates per
phase, and LEARN.md content per phase. The stack is a data source —
it contains no LLM calls and no I/O.

---

## Files to create

### `speclearn/stacks/base.py`

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PhaseTemplate:
    number: int
    name: str
    description: str
    tasks: list[str]
    owasp_checks: list[str]
    done_criteria: list[str]
    suggested_prompt: str
    learn_content: str  # populated only when --learn flag set


class StackError(Exception):
    pass


class BaseStack(ABC):
    name: str
    phase_count: int

    @abstractmethod
    def get_rules(self) -> str: ...

    @abstractmethod
    def get_phases(self) -> list[PhaseTemplate]: ...

    @abstractmethod
    def get_learn_content(self, phase_num: int) -> str: ...
```

### `speclearn/stacks/fastapi.py`

```python
from speclearn.stacks.base import BaseStack, PhaseTemplate, StackError


class FastAPIStack(BaseStack):
    name = "fastapi"
    phase_count = 8
    ...
```

**8 phases:**

| # | Name | Core tasks |
|---|------|-----------|
| 1 | SQLAlchemy Models & Migrations | Models, Alembic init, first migration |
| 2 | Pydantic Schemas | Request + response schemas, no routes yet |
| 3 | Service Layer | Business logic, no HTTP knowledge in services |
| 4 | Dependencies | Auth dependency, DB session, permission checks |
| 5 | Route Handlers | Routers, route handlers, wire to services |
| 6 | Auth & Security Gate | JWT or session auth, password hashing, OWASP check |
| 7 | Integration Tests | Full request-response tests, mocked DB |
| 8 | Breaker Review | Claude checks its own output for antipatterns |

**LEARN.md content per phase** must include all four sections:
1. Why this phase order (what breaks if you do it out of order)
2. What breaks without this gate (the failure mode)
3. Senior developer check (what an experienced dev looks for)
4. Context degradation signals for this phase (what to watch for in Claude's output)

**OWASP checks per phase:**

| Phase | OWASP checks |
|-------|-------------|
| 1 | A04 (Insecure Design): no business logic in models |
| 2 | A03 (Injection): Pydantic validators on all user input fields |
| 3 | A01 (Broken Access Control): services don't bypass auth |
| 4 | A07 (Auth Failures): dependency enforces auth on all protected routes |
| 5 | A05 (Misconfiguration): no debug routes, no unauthenticated admin endpoints |
| 6 | A02 (Crypto Failures): bcrypt not md5, JWT secret from env not hardcoded |
| 7 | A09 (Logging Failures): logs don't contain passwords or tokens |
| 8 | All: breaker re-checks all prior OWASP gates |

**Rules content** (returned by `get_rules()`):

```markdown
# FastAPI Rules

## Build order (mandatory)
Models → Schemas → Services → Dependencies → Routes → Auth → Tests → Breaker

Never create route handlers before schemas exist.
Never put business logic in route handlers.
Never skip the service layer.

## SQLAlchemy 2.0
- Use `Mapped[T]` annotations, not Column(String)
- Async sessions only if you explicitly need async — default to sync
- Never call session methods outside of dependency scope

## Pydantic v2
- `model_config = ConfigDict(from_attributes=True)` for ORM models
- Separate request and response schemas — never share
- Use `Annotated[str, Field(min_length=1)]` not `str = ""` defaults

## Dependency injection
- DB session via `Depends(get_db)` — never import session directly
- Current user via `Depends(get_current_user)` on all protected routes
- Permissions as dependencies, not if-statements in route handlers

## Security
- `response_model=` on every route — controls what leaks in responses
- Never return ORM objects directly from routes
- Passwords hashed with passlib bcrypt — never md5, sha1, or plain
- JWT secret from environment variable — never hardcoded

## What Claude gets wrong in FastAPI
- Putting validation logic in routes instead of schemas
- Forgetting `response_model=` and leaking password hashes
- Using `db.query(Model)` (SQLAlchemy 1.x) instead of `select(Model)`
- Creating `async def` routes when sync is sufficient
- Importing models in schemas (circular import risk)
```

---

## Tests to write

### `tests/test_fastapi_stack.py`

```python
import pytest
from speclearn.stacks.fastapi import FastAPIStack
from speclearn.stacks.base import StackError


@pytest.fixture
def stack() -> FastAPIStack:
    return FastAPIStack()


def test_phase_count_is_eight(stack):
    assert stack.phase_count == 8


def test_get_phases_returns_eight_phases(stack):
    phases = stack.get_phases()
    assert len(phases) == 8


def test_phases_are_numbered_one_to_eight(stack):
    phases = stack.get_phases()
    numbers = [p.number for p in phases]
    assert numbers == list(range(1, 9))


def test_every_phase_has_owasp_checks(stack):
    for phase in stack.get_phases():
        assert len(phase.owasp_checks) > 0, f"Phase {phase.number} has no OWASP checks"


def test_every_phase_has_done_criteria(stack):
    for phase in stack.get_phases():
        assert len(phase.done_criteria) > 0, f"Phase {phase.number} has no done criteria"


def test_every_phase_has_suggested_prompt(stack):
    for phase in stack.get_phases():
        assert len(phase.suggested_prompt) > 20, f"Phase {phase.number} suggested prompt too short"


def test_get_learn_content_returns_string_for_valid_phase(stack):
    content = stack.get_learn_content(1)
    assert isinstance(content, str)
    assert len(content) > 100


def test_get_learn_content_raises_for_invalid_phase(stack):
    with pytest.raises(StackError, match="phase"):
        stack.get_learn_content(99)


def test_get_learn_content_raises_for_zero_phase(stack):
    with pytest.raises(StackError):
        stack.get_learn_content(0)


def test_get_rules_returns_nonempty_string(stack):
    rules = stack.get_rules()
    assert len(rules) > 200


def test_get_rules_mentions_build_order(stack):
    rules = stack.get_rules()
    assert "Models" in rules
    assert "Schemas" in rules
    assert "Services" in rules


def test_phase_one_is_models(stack):
    phase = stack.get_phases()[0]
    assert "model" in phase.name.lower() or "migration" in phase.name.lower()


def test_phase_six_is_auth(stack):
    phase = stack.get_phases()[5]
    assert "auth" in phase.name.lower() or "security" in phase.name.lower()
```

---

## Suggested opening prompt

```
Read tests/test_fastapi_stack.py and docs/specs/phase_09_fastapi_stack.md.

Implement speclearn/stacks/base.py and speclearn/stacks/fastapi.py.

FastAPIStack must:
- Define exactly 8 phases in the correct build order
- Every phase must have owasp_checks, done_criteria, and suggested_prompt
- get_learn_content() raises StackError for phase numbers outside 1-8
- get_rules() returns a substantial string covering build order, 
  SQLAlchemy 2.0, Pydantic v2, and security rules

Write the LEARN.md content as multi-line strings inside the phase
definitions — do not use a separate file or LLM call.

Run failing tests first.
```

---

## Done criteria

- [ ] All stack tests pass
- [ ] Exactly 8 phases, numbered 1–8
- [ ] Every phase has OWASP checks, done criteria, suggested prompt
- [ ] `get_learn_content(99)` raises `StackError`
- [ ] Rules string covers build order, SQLAlchemy 2.0, Pydantic v2, security
- [ ] Ruff and pyright pass

---

## OWASP

- **A04 Insecure Design**: The phase order itself is a security control — routes must not exist before auth dependencies. Verify phase 4 (dependencies) always precedes phase 5 (routes) in the returned list.

---

## Commit

```
feat(stack): FastAPI stack with 8-phase definitions and OWASP gates
```
