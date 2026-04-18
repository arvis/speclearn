# Phase 10 — Init Command: Spec Generation
**Task 1.10 | Tests first**

---

## Goal

`speclearn init` reads the cleared plan, estimates tokens, confirms with
the user, then generates PLAN.md, RULES.md, CLAUDE.md, phase files, and
optionally LEARN.md files. Nothing generates if plan is not cleared.

CLAUDE.md is a first-class output — not optional. It is the file Claude
reads at the start of every session. Generating it here is the first
time the developer sees what it is and what goes in it.

---

## Files to create

### `speclearn/generators/plan_gen.py`

```python
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import RoleResult
from speclearn.stacks.base import BaseStack


def generate_plan(
    idea: str,
    stack: BaseStack,
    role_results: list[RoleResult],
    provider: BaseProvider,
) -> str:
    """
    Generates PLAN.md content. Returns the full Markdown string.
    """
    ...
```

Prompt strategy:
- System: "You are a technical spec writer. Generate a structured PLAN.md."
- User: idea text + role results summary + stack name
- Output must include: Project Overview, Phase Breakdown (matching stack phases), Known Risks
- If guard was skipped (detected via role_results metadata), inject warning at top

### `speclearn/generators/rules_gen.py`

```python
def generate_rules(
    idea: str,
    stack: BaseStack,
    provider: BaseProvider,
) -> str:
    """
    Returns customised RULES.md — stack base rules plus project-specific notes.
    """
    ...
```

Strategy:
- Start with `stack.get_rules()` as the base
- Prompt Claude to add project-specific rules derived from the idea
- Output: base rules + "## Project-specific rules" section

### `speclearn/generators/phase_gen.py`

```python
from speclearn.stacks.base import PhaseTemplate


def generate_phases(
    plan_text: str,
    stack: BaseStack,
) -> list[str]:
    """
    Returns one Markdown string per phase. No LLM call — uses stack
    phase templates directly, with plan context interpolated.
    """
    ...
```

Each phase file content:
```markdown
# Phase {N} — {name}

## Tasks
{tasks list}

## Suggested opening prompt
{suggested_prompt from stack}

## OWASP checks
{owasp_checks from stack}

## Done criteria
{done_criteria from stack}
```

Note: `generate_phases` does not call the LLM — it formats stack
templates. Only `plan_gen` and `rules_gen` use the provider.

### `speclearn/generators/claude_gen.py`

```python
from speclearn.stacks.base import BaseStack
from speclearn.config import SpeclearnConfig


def generate_claude_md(
    idea: str,
    stack: BaseStack,
    config: SpeclearnConfig,
) -> str:
    """
    Generates CLAUDE.md for the target project. No LLM call — pure
    template. Returns the full Markdown string.
    """
    ...
```

**No LLM call.** CLAUDE.md is generated from a template using known
values — stack rules, config, and idea title. It does not need
generation cost.

**Output structure:**

```markdown
# {project name from idea} — CLAUDE.md

## What this project is
{first paragraph from idea file}

## Commands
{stack-specific commands — from stack.get_rules()}

## Non-negotiable rules
{condensed rule list from stack — max 8 bullet points}

## Current phase
Phase 1 — start here.
Read .speclearn/phases/phase_1.md before opening a session.

## Context window hygiene
This file is what Claude reads at the start of every session.
Keep it short. Do not paste your entire codebase here.

If Claude starts ignoring rules or contradicting earlier decisions,
start a fresh session and re-read this file plus the current phase file.
That is all Claude needs to get back on track.

Signs your session has lost context:
- Suggests pip instead of {stack package manager}
- Contradicts Phase 1 decisions made earlier
- Ignores rules it was following 20 messages ago
- Adds complexity you didn't ask for

When you see these: don't keep pushing. Start fresh.
```

The "Context window hygiene" section is the teaching moment — the
first time the developer reads an explanation of why CLAUDE.md exists.

### `speclearn/generators/learn_gen.py`

```python
def generate_learn(
    phase_num: int,
    stack: BaseStack,
    plan_text: str,
    provider: BaseProvider,
) -> str:
    """
    Generates LEARN.md for a single phase. LLM-enhanced version of
    stack.get_learn_content() with plan-specific context added.
    """
    ...
```

### `speclearn/commands/init.py` (complete)

```python
def init(
    project_dir: Path = typer.Option(Path("."), help="Project root"),
    learn: bool = typer.Option(False, "--learn", help="Generate LEARN.md per phase"),
    lean: bool = typer.Option(False, "--lean", help="Minimal token mode"),
) -> None:
    ...
```

**Command flow:**

1. Load state — if `plan_cleared` is False → print error with hint, exit
2. Check guard status → warn if skipped (does not block for product in --lean mode, but still warns)
3. If `--lean` and `--learn` both set → warn "Using --learn; --lean ignored"
4. Load idea file via `find_idea_file` / `load_idea`
5. Load role results from `.speclearn/plan/role_results.json`
6. Load stack (`FastAPIStack`)
7. Estimate tokens → display via `format_cost_summary`
8. Prompt: "Generate spec? [Y/n]" — exit on N
9. Run generators in order:
   - `generate_plan()` → write `.speclearn/PLAN.md`
   - `generate_rules()` → write `.speclearn/RULES.md`
   - `generate_claude_md()` → write `CLAUDE.md` at **project root** (not inside `.speclearn/`)
   - `generate_phases()` → write `.speclearn/phases/phase_{N}.md`
   - If `--learn`: `generate_learn()` per phase → write `.speclearn/learn/phase_{N}_LEARN.md`
10. Update state: `current_phase = 1`, save
11. Print file tree of what was created — CLAUDE.md appears at the top

---

## Tests to write

### `tests/test_generators.py`

```python
import pytest
from unittest.mock import MagicMock
from speclearn.generators.phase_gen import generate_phases
from speclearn.generators.plan_gen import generate_plan
from speclearn.stacks.fastapi import FastAPIStack


def make_mock_provider(output: str = "Generated content") -> MagicMock:
    provider = MagicMock()
    provider.generate.return_value = output
    return provider


def test_generate_phases_returns_eight_strings():
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    assert len(phases) == 8


def test_generate_phases_each_contains_owasp():
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    for i, phase in enumerate(phases):
        assert "OWASP" in phase, f"Phase {i+1} missing OWASP section"


def test_generate_phases_each_contains_done_criteria():
    stack = FastAPIStack()
    phases = generate_phases("# My plan", stack)
    for phase in phases:
        assert "Done criteria" in phase or "done criteria" in phase.lower()


def test_generate_phases_no_llm_call():
    stack = FastAPIStack()
    provider = MagicMock()
    generate_phases("# My plan", stack)
    provider.generate.assert_not_called()


def test_generate_plan_calls_provider():
    from speclearn.roles.base import RoleResult
    stack = FastAPIStack()
    provider = make_mock_provider("# Generated PLAN")
    result = generate_plan("My idea", stack, [], provider)
    assert provider.generate.called
    assert isinstance(result, str)


def test_generate_plan_returns_provider_output():
    from speclearn.roles.base import RoleResult
    stack = FastAPIStack()
    provider = make_mock_provider("# My PLAN content")
    result = generate_plan("My idea", stack, [], provider)
    assert "My PLAN content" in result


# --- claude_gen ---

def test_generate_claude_md_returns_string():
    from speclearn.generators.claude_gen import generate_claude_md
    from speclearn.config import SpeclearnConfig
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My Book API\nA REST API for books.", stack, config)
    assert isinstance(result, str)
    assert len(result) > 100


def test_generate_claude_md_contains_context_hygiene_section():
    from speclearn.generators.claude_gen import generate_claude_md
    from speclearn.config import SpeclearnConfig
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My API\nA test project.", stack, config)
    assert "context" in result.lower()
    assert "session" in result.lower()


def test_generate_claude_md_no_llm_call():
    from speclearn.generators.claude_gen import generate_claude_md
    from speclearn.config import SpeclearnConfig
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="fun")
    provider = MagicMock()
    generate_claude_md("# Idea", stack, config)
    provider.generate.assert_not_called()


def test_generate_claude_md_mentions_current_phase():
    from speclearn.generators.claude_gen import generate_claude_md
    from speclearn.config import SpeclearnConfig
    stack = FastAPIStack()
    config = SpeclearnConfig(stack="fastapi", provider="claude", intent="product")
    result = generate_claude_md("# My API\nA test project.", stack, config)
    assert "Phase 1" in result
```

### `tests/test_init_command.py`

```python
def test_init_without_cleared_plan_exits_with_message(tmp_path):
    from typer.testing import CliRunner
    from speclearn.cli import app
    runner = CliRunner()
    # No state set up — plan_cleared defaults to False
    result = runner.invoke(app, ["init", "--project-dir", str(tmp_path)])
    assert result.exit_code != 0
    assert "plan" in result.output.lower()


def test_init_lean_and_learn_shows_warning(tmp_path):
    # Set up cleared state
    from speclearn.state import SpeclearnState, save_state
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    save_state(SpeclearnState(guard_completed=True, plan_cleared=True), spec_dir / "state.json")
    # ... also need config, idea file, role_results
    # Invoke with --lean and --learn → should warn
    ...


def test_init_creates_plan_md(tmp_path):
    # Full setup with mocked provider
    ...
    assert (tmp_path / ".speclearn" / "PLAN.md").exists()


def test_init_creates_eight_phase_files(tmp_path):
    ...
    phase_files = list((tmp_path / ".speclearn" / "phases").glob("*.md"))
    assert len(phase_files) == 8


def test_init_creates_claude_md_at_project_root(tmp_path):
    # Full setup with mocked provider
    ...
    assert (tmp_path / "CLAUDE.md").exists()
    content = (tmp_path / "CLAUDE.md").read_text()
    assert "context" in content.lower()
```

---

## Suggested opening prompt

```
Read tests/test_generators.py and docs/specs/phase_10_init_command.md.

Implement in this order:
1. speclearn/generators/phase_gen.py — no LLM, formats stack templates
2. speclearn/generators/claude_gen.py — no LLM, template only
3. speclearn/generators/plan_gen.py — calls provider.generate()
4. speclearn/generators/rules_gen.py — starts from stack.get_rules()
5. speclearn/generators/learn_gen.py — LLM-enhanced learn content
6. speclearn/commands/init.py (complete) — orchestrates all generators

generate_phases() and generate_claude_md() must not call the provider.
Verify both with tests.

CLAUDE.md is written to the project root, not inside .speclearn/.

Run failing tests first.
```

---

## Done criteria

- [ ] Init without cleared plan exits with actionable message
- [ ] `--lean` + `--learn` warns and uses `--learn`
- [ ] `generate_phases` does not call LLM — pure template formatting
- [ ] `generate_claude_md` does not call LLM — pure template
- [ ] `CLAUDE.md` written to project root (not inside `.speclearn/`)
- [ ] `CLAUDE.md` contains a "Context window hygiene" section
- [ ] 8 phase files created in `.speclearn/phases/`
- [ ] PLAN.md and RULES.md created in `.speclearn/`
- [ ] LEARN.md files created only when `--learn` flag set
- [ ] State updated with `current_phase = 1` after successful run
- [ ] Ruff and pyright pass

---

## OWASP

- **A05 Security Misconfiguration**: Generated phase files inherit OWASP checks from stack — verify they appear in output, not silently dropped.
- **A03 Injection**: Idea text and role results passed to LLM as data. Do not use `.format()` with user content — use f-strings with clearly delimited sections.

---

## Commit

```
feat(init): spec generation — PLAN.md, RULES.md, CLAUDE.md, phase files, LEARN.md
```
