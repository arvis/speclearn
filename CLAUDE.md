# speclearn — CLAUDE.md

## What this project is

speclearn is a CLI tool that teaches developers to work with AI coding
agents safely and deliberately. It enforces research → planning → spec →
phase-gated implementation. The spec is the mechanism. Learning is the
product.

Primary audience: junior to mid-level developers using Claude Code for
the first time, or developers burned by agentic tools.

---

## Commands you will run constantly

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=speclearn --cov-report=term-missing

# Lint (read-only check)
uv run ruff check .

# Format + fix
uv run ruff check --fix . && uv run ruff format .

# Type check
uv run pyright

# Run the CLI locally
uv run speclearn --help
uv run speclearn guard
uv run speclearn plan
uv run speclearn init
```

---

## Non-negotiable rules

| Rule | Why |
|------|-----|
| **uv only** — never pip, virtualenv, conda | speclearn enforces uv on its users; it must practice what it preaches |
| **Always run inside uv's virtual environment** — never use system Python or global installs; `uv run` handles this automatically; Docker is out of scope for this project | prevents "works on my machine" issues and models the habit speclearn teaches |
| **ruff only** — never black, flake8, isort | one linter, zero config fights |
| **pytest only** — never unittest | consistent test runner across all contributors |
| **Type hints on ALL functions** — no exceptions | pyright strict is enabled; untyped functions are errors |
| **No code before specs are reviewed** | do not write any source code until the relevant `docs/specs/` file has been reviewed and confirmed — code written before review forces the spec to follow the code, which defeats the purpose |
| **Tests first, unhappy path first** | speclearn teaches this discipline — it must demonstrate it |
| **Never `--no-verify` on git commits** | bypassing hooks is what we warn users never to do |
| **Never `git push --force`** | covered by guard; we must not violate our own gates |
| **Commit after every phase** — one commit per completed phase, using `feat(pN/scope): ...` | phases are the atomic unit of progress; uncommitted work is invisible work |

---

## Architecture at a glance

```
speclearn/
├── cli.py              typer app, registers all commands
├── commands/           one file per CLI command (guard, plan, init)
├── generators/         LLM-driven file generators (plan, rules, phases, learn)
├── roles/              planning roles (researcher, pm, devil, architect, security)
├── stacks/             stack definitions (fastapi — Phase 1 only)
├── providers/          LLM provider clients (claude — Phase 1 only)
├── guards/             gate rules, wizard, settings.json templates
├── tokens/             token estimator and usage tracker
├── templates/          Jinja2 templates (.j2 files)
├── config.py           .speclearn/config.yml loader/saver
└── state.py            .speclearn/state.json loader/saver
```

Key invariant: **commands orchestrate, generators produce, roles decide.**
Commands never call the LLM directly — they call generators. Generators
never read state — they receive it as arguments.

---

## Error handling contract

- Every module defines its own exception class (e.g. `ConfigError`, `StateError`, `IdeaError`, `ProviderError`)
- Error messages always include a **hint** — what the user should do next
- Never raise bare `Exception`, `ValueError`, or `KeyError` to the user
- Never let a stack trace reach the terminal — catch at command level and print with rich

---

## Current implementation phase

**Phase 1 — MVP (in progress)**

Phases completed:
- None yet

Current task:
- Task 1.1 — Project scaffold

See `docs/specs/` for detailed task specs.
See `PLAN.md` for full phase breakdown.

---

## What ships in Phase 1

- `speclearn guard` — 5-gate wizard, generates `.claude/settings.json`
- `speclearn plan` — intent selection + 5 planning roles
- `speclearn init` — reads cleared plan, generates spec files
- FastAPI stack only, Claude API provider only
- `--learn` flag for LEARN.md generation per phase

## What does NOT ship in Phase 1

- `speclearn next`, `speclearn check`, `speclearn context`
- Ollama provider
- Django stack
- `.speclearn.yml` team config

---

## Output folder structure (per target project)

When speclearn runs in a user's project, it writes to `.speclearn/`:

```
.speclearn/
├── config.yml        stack, provider, intent, flags
├── state.json        current phase, token usage, guard/plan status
├── idea.md           user's project description
├── plan/
│   ├── role_results.json
│   └── cleared.json
├── PLAN.md           generated project plan
├── RULES.md          stack rules
├── phases/
│   ├── phase_1.md
│   └── ...
└── learn/            --learn flag only
    └── phase_1_LEARN.md
```

This folder is **not** used for speclearn's own development specs.
Development specs live in `docs/specs/`.

---

## Testing conventions

- One test file per source module: `tests/test_config.py` for `config.py`
- Test file for integration: `tests/test_integration.py`
- Unhappy path tests are written first and named `test_<thing>_<failure_case>`
- Use `tmp_path` fixture for all file I/O — never write to the project directory in tests
- LLM calls are always mocked — never hit the real API in tests
- Use `httpx.MockTransport` or `respx` for mocking HTTP

---

## Commit conventions

```
type(pN/scope): description
```

Types: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`
Scopes: `guard`, `plan`, `init`, `next`, `context`, `check`, `stack`, `provider`, `scaffold`

`N` is the phase number. Cross-phase or scaffold commits may omit the phase prefix.

Example: `feat(p6/provider): add Claude API client with httpx`
