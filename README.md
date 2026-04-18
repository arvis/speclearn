# speclearn

A CLI tool that teaches developers to work with AI coding agents safely and deliberately.

---

## What speclearn teaches

Using speclearn, you will learn to:

1. **Research before building** — competitive landscape, existing solutions, and why your project is different. Not invented here is a failure mode. Knowing the space isn't.

2. **Plan and scope clearly** — who is this for, what does success look like, and what are you explicitly *not* building. Scope you don't define upfront gets defined by the AI agent for you.

3. **Defend your assumptions before you invest in them** — five reviewer roles challenge your plan from different angles. The Devil's Advocate exists to find the flaw before you build it in.

4. **Set boundaries for AI agents — structure, not just trust** — Claude Code is powerful and will do exactly what you ask. speclearn helps you ask the right things by generating permission gates, stack rules, and phase-gated specs before you open a session.

5. **Phase discipline** — the right build order, OWASP security checks per phase, and a commit gate at each phase boundary. Routes built before schemas exist always diverge. Auth added after routes always gets skipped somewhere.

6. **Context window hygiene** — when to start a fresh session, how to re-anchor Claude after it drifts, and why a short CLAUDE.md at the start of every session is worth more than 50 messages of correction mid-session.

7. **Minimise token spend** — how to write a tight `idea.md` that gives Claude exactly what it needs and nothing more. Verbose specs cost more and produce worse output. speclearn teaches prompt discipline alongside coding discipline.

---

## Why this exists — the horror stories

These incidents are illustrative, not fabricated.

- An overnight agent session wiped `src/` while the developer slept.
- A production database was migrated by Claude without human review.
- Real Stripe charges were created during local testing.

Each of these was preventable. speclearn generates the gates that prevent them.

---

## Quick start

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/) and an Anthropic API key.

```bash
# Clone and set up
git clone https://github.com/viestards/speclearn
cd speclearn
uv sync

export ANTHROPIC_API_KEY=your-key-here

# In your project directory:
uv run speclearn guard    # Set agent boundaries — 5 minutes, prevents the horror stories
uv run speclearn plan     # Plan your project with 5 reviewer roles
uv run speclearn init     # Generate your spec files
```

After `speclearn init`, read `.speclearn/phases/phase_1.md` before opening your first Claude Code session.

---

## Command reference

| Command | What it does |
|---------|-------------|
| `speclearn guard` | Runs the 5-gate permission wizard, writes `.claude/settings.json` |
| `speclearn plan` | Intent selection + 5 planning roles, clears your idea for spec generation |
| `speclearn init` | Generates PLAN.md, RULES.md, CLAUDE.md, and 8 phase files |

```
speclearn plan  --provider  [claude]   LLM provider
                --stack     [fastapi]  Technology stack

speclearn init  --learn                Generate LEARN.md per phase
                --lean                 Minimal token mode — shorter prompts, lower cost
```

---

## How it works

```
speclearn guard  →  .claude/settings.json  (agent permission gates)
speclearn plan   →  .speclearn/plan/       (role review results, cleared flag)
speclearn init   →  .speclearn/            (PLAN.md, RULES.md, phases/, CLAUDE.md at root)
```

Each command gates the next. You cannot run `init` before `plan` clears.

---

## The CLAUDE.md file

`speclearn init` writes a `CLAUDE.md` to your project root. Claude Code reads this at the start of every session. It contains your project description, stack rules, and which phase you're on.

When Claude drifts — ignoring rules, adding complexity you didn't ask for, contradicting earlier decisions — don't correct it mid-session. Start fresh and re-read CLAUDE.md plus the current phase file. That is all it needs.

---

## Contributing

- Open an issue before a PR
- Tests first, unhappy path first — PRs without tests are not merged
- `uv run pytest` must pass — no exceptions
- `uv run ruff check .` and `uv run pyright` must pass
- Commit convention: `type(pN/scope): description`

```bash
uv run pytest
uv run pytest --cov=speclearn --cov-report=term-missing
uv run ruff check --fix . && uv run ruff format .
uv run pyright
```
