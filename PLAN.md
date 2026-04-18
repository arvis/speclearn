# speclearn — PLAN.md
# AI-assisted development teaching tool
# For use with Claude Code

---

## Project Overview

speclearn is a CLI tool that teaches developers how to
work with AI coding agents safely, deliberately, and
effectively. It enforces a discipline of research →
planning → spec → guarded implementation → phase-gated
development. The spec is the mechanism. Learning is
the product.

A key teaching goal is token discipline: writing tight
idea.md files, using --lean mode when appropriate, and
understanding that concise, well-scoped prompts produce
better output at lower cost than verbose ones. speclearn
teaches prompt economics alongside coding discipline.

Primary audience: junior to mid-level developers
adopting Claude Code for the first time, or developers
who have had bad experiences with agentic coding tools.

Stack: Python, typer (CLI), rich (terminal output),
httpx (API calls), pyyaml (config), jinja2 (templates)
Package manager: uv only. No pip anywhere.

---

## Rules

See RULES.md. Key constraints for Claude Code:
- uv only — never pip, never virtualenv, never conda
- Always run inside uv's virtual environment — never system Python,
  never global installs; `uv run` handles this automatically
  (Docker is out of scope for this project)
- ruff for linting and formatting — never black or flake8
- pytest — never unittest
- Type hints on ALL functions — speclearn depends on them
- Tests first, unhappy path first
- Commit after every phase — speclearn next handles this
- Never use --no-verify on git commits

---

## Repository layout

```
speclearn/             ← this repo
├── CLAUDE.md          ← Claude Code context (read every session)
├── PLAN.md            ← this file
├── RULES.md           ← development rules (uv, ruff, pyright, etc.)
├── docs/
│   └── specs/         ← implementation specs, one file per phase
│       ├── phase_01_scaffold.md
│       ├── phase_02_config_state.md
│       └── ...
└── speclearn/         ← package source (see Architecture below)
```

---

## Architecture

```
speclearn/
├── cli.py                   # typer app, registers commands
├── commands/
│   ├── guard.py             # gate setup wizard
│   ├── plan.py              # planning phase + roles
│   ├── init.py              # spec generation
│   ├── next.py              # phase advancement + gates
│   ├── learn.py             # show LEARN.md current phase
│   ├── check.py             # breaker agent (Phase 2)
│   └── context.py           # context helper (Phase 2)
├── generators/
│   ├── plan_gen.py          # PLAN.md generator
│   ├── rules_gen.py         # RULES.md generator
│   ├── learn_gen.py         # LEARN.md generator
│   └── phase_gen.py         # phase task file generator
├── roles/
│   ├── base.py              # abstract role interface
│   ├── researcher.py        # Role 1 — research check
│   ├── pm.py                # Role 2 — product manager
│   ├── devil.py             # Role 3 — devil's advocate
│   ├── architect.py         # Role 4 — technical feasibility
│   ├── security.py          # Role 5 — security reviewer
│   └── portfolio.py         # Portfolio reviewer (special)
├── stacks/
│   ├── base.py              # abstract stack interface
│   ├── django.py            # Django/DRF rules + phases
│   └── fastapi.py           # FastAPI rules + phases
├── providers/
│   ├── base.py              # abstract provider interface
│   ├── claude.py            # Claude API client
│   └── ollama.py            # Ollama client (Phase 2)
├── guards/
│   ├── wizard.py            # guard setup wizard
│   ├── gates.py             # gate rule definitions
│   └── templates.py         # settings.json templates
├── tokens/
│   ├── estimator.py         # pre-generation estimation
│   └── tracker.py           # usage tracking
├── templates/
│   ├── idea.md.j2           # idea file template
│   ├── plan.md.j2           # PLAN.md template
│   ├── rules.md.j2          # RULES.md template
│   └── learn.md.j2          # LEARN.md template
├── config.py                # .speclearn.yml loader
└── state.py                 # phase state management
```

Output folder structure (per project):
```
.speclearn/
├── config.yml               # stack, provider, intent, flags
├── state.json               # current phase, token usage
├── idea.md                  # user's project description
├── plan/
│   ├── role_results.json    # what each role found
│   └── cleared.json         # cleared timestamp + summary
├── PLAN.md                  # generated project plan
├── RULES.md                 # stack rules
├── phases/
│   ├── phase_1.md
│   ├── phase_2.md
│   └── ...
└── learn/                   # --learn flag only
    ├── phase_1_LEARN.md
    └── ...
```

---

## Phase 1 — MVP

**Goal:** Working `speclearn guard`, `speclearn plan`,
and `speclearn init` commands. FastAPI stack only.
Claude API provider only. --learn flag supported.

**What ships:**
- guard wizard (5 gates, generates .claude/settings.json)
- guard skip warnings (soft/hard by intent)
- plan command (intent selection + 5 roles)
- init command (reads cleared plan, generates spec)
- idea.md auto-detection and template generation
- Token estimator before generation
- --learn flag generates LEARN.md per phase
- --lean flag for minimal token mode
- rich terminal output throughout

**What does NOT ship in Phase 1:**
- speclearn next (Phase 2)
- speclearn check (Phase 2)
- speclearn context (Phase 2)
- Ollama provider (Phase 2)
- Django stack (Phase 2 — FastAPI first)
- .speclearn.yml team config (Phase 2)

---

### Phase 1 — Task Breakdown

---

#### Task 1.1 — Project scaffold
**Tests first.**

Create project structure with uv:
```bash
uv init speclearn
uv add typer rich httpx pyyaml jinja2
uv add --dev pytest pytest-cov ruff pyright
```

Files to create:
- `pyproject.toml` with ruff + pyright config
- `.pre-commit-config.yaml` with ruff hooks
- `speclearn/__init__.py`
- `speclearn/cli.py` — empty typer app, registers no commands yet
- `tests/__init__.py`
- `tests/test_cli.py` — test that CLI loads without error

Unhappy path tests:
- CLI with unknown command returns helpful error
- CLI with no arguments shows help, not stack trace

Commit message: `feat: project scaffold, empty CLI`

---

#### Task 1.2 — Config and state
**Tests first.**

`speclearn/config.py`:
- `SpeclearnConfig` dataclass: stack, provider, intent,
  learn_mode, lean_mode
- `load_config(path)` — reads .speclearn/config.yml
- `save_config(config, path)` — writes config
- `config_exists(path)` — bool check

`speclearn/state.py`:
- `SpeclearnState` dataclass: current_phase, completed_phases,
  guard_completed, plan_cleared, token_usage dict
- `load_state(path)` — reads .speclearn/state.json
- `save_state(state, path)` — writes state
- `is_guard_complete(path)` — bool
- `is_plan_cleared(path)` — bool

Unhappy path tests:
- load_config on missing file raises clean error with hint
- load_state on corrupted JSON raises clean error
- load_config on wrong schema version warns user

Commit message: `feat: config and state management`

---

#### Task 1.3 — Guard command
**Tests first. Security gate — extra care.**

`speclearn/commands/guard.py`:
- Intent-aware wizard, 5 gates
- Gate 1: Filesystem (deny list for rm, find -delete etc)
- Gate 2: Git (deny force push, rebase, --no-verify)
- Gate 3: Database (deny alembic upgrade, drop, truncate)
- Gate 4: External services (.env structure generation)
- Gate 5: Commit safety (clean working tree check)
- Generates `.claude/settings.json`
- Generates `.env.example`, updates `.gitignore`
- Saves guard_completed to state.json
- Safety levels: strict (product/portfolio), moderate
  (learning), minimal (fun)

`speclearn/guards/gates.py`:
- `GATE_RULES` dict — deny/allow lists per gate
- `build_settings_json(gates, intent)` — generates
  Claude Code settings structure
- `get_safety_level(intent)` — returns strict/moderate/minimal

`speclearn/guards/wizard.py`:
- `run_guard_wizard(intent)` — orchestrates gate walkthrough
- Each gate: show horror story, show rules, confirm/customize

Unhappy path tests:
- Guard run twice warns user, asks if they want to reset
- Guard with no git repo detected warns about Gate 5
- Guard generates valid JSON that Claude Code can parse
- .gitignore update doesn't duplicate existing entries

Commit message: `feat: guard command with 5 gates`

---

#### Task 1.4 — Guard skip warnings
**Tests first.**

Add to `speclearn/commands/guard.py` and relevant commands:
- `check_guard_status(state, intent)` — returns warning level
- Soft warning for learning/fun if guard skipped
- Hard warning (requires "I UNDERSTAND THE RISKS") for
  product/portfolio
- Warning injected into any generated PLAN.md if skipped
- Warning shown at start of every speclearn command
  if guard not completed for product intent

Unhappy path tests:
- Hard warning without typing exact phrase does not proceed
- Warning appears on every invocation, not just first
- State correctly tracks guard_completed after guard runs

Commit message: `feat: guard skip warnings by intent level`

---

#### Task 1.5 — Idea file handling
**Tests first.**

`speclearn/templates/idea.md.j2`:
- Template with sections: what you're building, users,
  features, integrations, priorities, tech constraints

`speclearn/commands/init.py` (partial — idea loading only):
- `find_idea_file(project_dir)` — looks for idea.md or
  .speclearn/idea.md, returns path or None
- `load_idea(path)` — reads and validates idea content
- `generate_idea_template(path)` — creates idea.md from template
- Auto-detection: if idea.md exists, use it without --from flag

Unhappy path tests:
- Missing idea file with no --from flag: generate template,
  inform user, exit cleanly
- Empty idea file: warn user, do not proceed
- Idea file with only whitespace: treated as empty

Commit message: `feat: idea file detection and template generation`

---

#### Task 1.6 — Provider: Claude API
**Tests first. Use httpx mocks — no real API calls in tests.**

`speclearn/providers/base.py`:
- `BaseProvider` abstract class
- `generate(prompt, system, max_tokens)` → str
- `estimate_tokens(text)` → int

`speclearn/providers/claude.py`:
- `ClaudeProvider(BaseProvider)`
- Uses `claude-sonnet-4-20250514` model
- Reads `ANTHROPIC_API_KEY` from environment
- Raises clean `ProviderError` if key missing
- `generate()` implementation
- `estimate_tokens()` — rough character-based estimate

`speclearn/tokens/estimator.py`:
- `estimate_generation_cost(idea_text, stack, learn_mode)` → dict
  Returns: spec_tokens, learn_tokens, total_tokens, approx_usd
- `format_cost_summary(estimate)` → rich-formatted string
  for terminal display before generation

Unhappy path tests:
- Missing API key: clean error with setup instructions
- API rate limit: clean error with retry suggestion
- API timeout: clean error, not stack trace
- estimate_tokens on empty string returns 0 not error

Commit message: `feat: Claude API provider with token estimator`

---

#### Task 1.7 — Plan command: intent selection
**Tests first.**

`speclearn/commands/plan.py` (partial):
- Intent selection prompt using rich interactive menu
- Options: Product, Learning, Portfolio, Fun
- Saves intent to .speclearn/config.yml
- Checks guard status, shows appropriate warning if skipped
- Creates .speclearn/ directory structure if not exists

Unhappy path tests:
- Running plan before guard on product intent: hard warning
- .speclearn/ already exists with cleared plan: warn user
  and confirm before overriding
- Invalid intent selection handled gracefully

Commit message: `feat: plan command intent selection`

---

#### Task 1.8 — Plan command: role system
**Tests first. This is the core product feature.**

`speclearn/roles/base.py`:
- `BaseRole` abstract class
- `name`, `description`, `intent_applicability` attributes
- `run(idea_text, previous_results, provider)` → RoleResult
- `RoleResult` dataclass: verdict (cleared/challenged/blocked),
  questions asked, answers received, summary, concerns list

`speclearn/roles/researcher.py`:
- Checks for existing solutions
- Asks about competitive landscape
- Warns if idea matches known existing tools
- Clears if developer can articulate differentiation

`speclearn/roles/pm.py`:
- Forces scope definition
- Asks: who is primary user, what is success in 3 months,
  what are you NOT building, simplest version
- Blocks if scope is undefined or unbounded

`speclearn/roles/devil.py`:
- Challenges core assumptions
- Asks: why would someone use this, most likely failure mode,
  most confident assumption that could be wrong
- Blocks if fundamental assumption cannot be defended

`speclearn/roles/architect.py`:
- Technical feasibility
- Asks: hardest technical problems, integration risk,
  hardest-to-reverse decisions, unknowns
- Learning mode: softer — asks what to learn, not feasibility

`speclearn/roles/security.py`:
- Data stored and ownership, breach impact,
  trust boundaries, compliance requirements
- Runs for all intents except fun

`speclearn/roles/portfolio.py`:
- Detects generic portfolio patterns (todo, blog, crud API,
  social clone, weather app, url shortener etc)
- Warns with genericness score — never blocks
- Suggests differentiators if generic detected
- Runs before other roles for portfolio intent

Role matrix by intent:
```python
ROLE_MATRIX = {
    "product":    [Researcher, PM, Devil, Architect, Security],
    "portfolio":  [Portfolio, PM, Devil, Architect],
    "learning":   [Architect, Security],  # softer tone
    "fun":        [Architect],            # lightest touch
}
```

`speclearn/commands/plan.py` (complete):
- Orchestrates roles in sequence
- Each role runs, verdict displayed
- Challenged: user must respond, role re-evaluates
- Blocked: user must revise idea, role reruns
- All cleared: saves role_results.json, sets plan_cleared
- Cannot call speclearn init until plan_cleared is True

Unhappy path tests:
- Blocked role cannot be bypassed
- Challenged role re-evaluates after user response
- Portfolio genericness warning shown but does not block
- Learning intent skips Researcher and PM roles
- Fun intent runs only Architect, never blocks
- Role results saved even if session interrupted midway

Commit message: `feat: role system for plan command`

---

#### Task 1.9 — Stack: FastAPI
**Tests first.**

`speclearn/stacks/base.py`:
- `BaseStack` abstract class
- `name`, `phase_count` attributes
- `get_rules()` → str (full RULES.md content)
- `get_phases()` → list[PhaseTemplate]
- `get_learn_content(phase_num)` → str

`speclearn/stacks/fastapi.py`:
- `FastAPIStack(BaseStack)`
- Phase definitions:
  1. SQLAlchemy Models & Alembic migrations
  2. Pydantic Schemas (request + response)
  3. Service layer
  4. Dependencies (auth, DB session, permissions)
  5. Route handlers & Routers
  6. Auth & Security Gate
  7. Integration Tests
  8. Breaker Review
- Rules from RULES_fastapi.md (already written)
- OWASP gate per phase (from curriculum doc)
- LEARN.md content per phase including:
  - Why this phase order
  - What breaks without this gate
  - Senior developer check
  - OWASP connection
  - Context degradation signals for this phase
  - Suggested opening prompt for Claude Code

Unhappy path tests:
- get_phases returns correct count (8)
- get_learn_content for invalid phase raises clean error
- Rules content includes all required sections

Commit message: `feat: FastAPI stack definition with phases`

---

#### Task 1.10 — Init command: spec generation
**Tests first.**

`speclearn/generators/plan_gen.py`:
- `generate_plan(idea, stack, roles_result, provider)` → str
- Uses idea file + role results as context
- Produces structured PLAN.md with phases

`speclearn/generators/rules_gen.py`:
- `generate_rules(idea, stack, provider)` → str
- Customises stack rules for the specific project
- Injects project-specific notes from idea file

`speclearn/generators/phase_gen.py`:
- `generate_phases(plan, stack)` → list[str]
- One file per phase
- Each phase includes:
  - Tasks for Claude Code
  - Suggested opening prompt
  - OWASP checks for this phase
  - Done criteria (breaker checklist)

`speclearn/generators/learn_gen.py`:
- `generate_learn(phase_num, stack, plan, provider)` → str
- Generates LEARN.md for a phase
- Includes all four sections per phase
- Context degradation signals section
- Only runs if --learn flag set

`speclearn/commands/init.py` (complete):
- Checks plan_cleared — exits with message if not
- Checks guard status — warns if skipped
- Shows token estimate, asks confirmation
- --lean flag: skip LEARN.md, shorter phase descriptions
- --learn flag: generate LEARN.md per phase
- Runs all generators
- Writes output to .speclearn/ folder
- Updates state.json

Unhappy path tests:
- Init without cleared plan: clean error with hint to run plan
- Init with no API key: clean error before any generation
- Init interrupted midway: partial output flagged in state
- Init with --lean and --learn simultaneously: warn, use --learn
- Generated PLAN.md validates against expected structure

Commit message: `feat: init command with spec generation`

---

#### Task 1.11 — Terminal output polish
**No tests needed — visual only.**

Using rich throughout:
- Progress bars during LLM generation
- Colored verdicts: green cleared, yellow challenged, red blocked
- Role headers with icons
- Token estimate table before generation
- File tree showing what was created after init
- Warning panels for guard skip
- Consistent panel styling across all commands

Commit message: `feat: rich terminal output polish`

---

#### Task 1.12 — Integration tests + README
**Tests first for integration. README last.**

Integration tests:
- Full guard → plan → init flow on a sample idea
- Mocked LLM responses for deterministic testing
- Verify .speclearn/ folder structure after init
- Verify state.json correct after each command
- Verify .claude/settings.json valid JSON after guard

README.md:
- What speclearn teaches (not what it does)
- Quick start: guard → plan → init
- Command reference
- Why this exists (the horror stories, briefly)
- Contributing guide

Commit message: `feat: integration tests and README`

---

## Phase 2 — Development Companion

**Goal:** speclearn next, speclearn context, speclearn check,
Ollama provider, Django stack, team config.

### Phase 2 tasks (defined in detail after Phase 1 ships)

- `speclearn next` — phase advancement with OWASP gates,
  clean working tree check, git commit at phase close
- `speclearn context` — minimal file list per phase,
  re-anchor prompt, /compact reminder, token estimate
- `speclearn check` — standalone breaker agent,
  runs OWASP checks + stack antipattern checks
- Ollama provider — local inference option
- Django/DRF stack — second stack, uses RULES_django_drf.md
- `.speclearn.yml` team config — shared rules per team
- Token usage tracking in state.json across all commands

---

## Phase 3 — Depth

**Goal:** Godot stack, advanced learning features,
supply chain awareness, documentation coaching.

### Phase 3 tasks (high level only)

- Godot stack — for King's Bounty project dogfood + publicity
- Gap 3: Suggested prompts per phase task file
- Gap 5: Debugging AI-generated code LEARN.md content
- Gap 6: Dependency evaluation before uv add
- Gap 7: Docstring quality coaching
- Java/Spring Boot stack (enterprise consulting enabler)
- VS Code extension wrapper (out of scope until Phase 3+)
- **speclearn for existing codebases** — apply spec-driven methodology
  to legacy or in-progress projects, not just greenfield. Architect role
  reads existing files; init generates a "current state" assessment before
  planning next phases. Significantly expands the audience.

---

## Commit conventions

All commits follow:
`type(scope): description`

Types: feat, fix, test, docs, refactor, chore
Scope: guard, plan, init, next, context, check, stack, provider

Example: `feat(guard): add Gate 5 commit safety check`

---

## Definition of done (per task)

A task is done when:
0. The `docs/specs/` file for this task has been reviewed and confirmed
   before any source code is written — this is a hard gate, not a suggestion
1. All tests written and passing (unhappy path first)
2. Ruff passes with zero warnings
3. Pyright passes with zero errors
4. Committed with meaningful message
5. `speclearn next` (once built) clears all gates

---

## Known risks

- LLM output is non-deterministic — generators must handle
  malformed or incomplete LLM responses gracefully
- Claude API rate limits during development — use mocks in
  tests, only hit real API for manual verification
- .claude/settings.json format may change as Claude Code
  evolves — treat as a versioned output, warn if format
  version changes
- Role system depends on LLM quality — roles must have
  fallback behavior if LLM gives vague non-answers
- `ClaudeProvider` has no httpx timeout — a slow or dropped
  connection hangs the CLI indefinitely with no feedback.
  Fix: add `timeout=30.0` to the `httpx.Client()` call in
  `providers/claude.py` before public release. Post-MVP.
