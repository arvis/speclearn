from speclearn.config import SpeclearnConfig
from speclearn.stacks.base import BaseStack


def generate_claude_md(
    idea: str,
    stack: BaseStack,
    config: SpeclearnConfig,  # noqa: ARG001
) -> str:
    first_para = idea.strip().split("\n\n")[0].lstrip("# ").strip()
    rules = stack.get_rules()

    return f"""\
# {first_para} — CLAUDE.md

## What this project is
{first_para}

## Stack rules
{rules}

## Non-negotiable rules
- Follow the {stack.name} build order exactly — do not skip phases
- Never put business logic in route handlers
- Never skip the service layer
- Use `response_model=` on every route
- Passwords hashed with bcrypt only
- JWT secret from environment variable — never hardcode
- Tests first, unhappy path first
- Commit at the end of every phase

## Current phase
Start at Phase 1. As you progress, check `.speclearn/state.json` for the
`current_phase` value and read `.speclearn/phases/phase_<N>.md` before
opening each session.

## Context window hygiene
This file is what Claude reads at the start of every session.
Keep it short. Do not paste your entire codebase here.

If Claude starts ignoring rules or contradicting earlier decisions,
start a fresh session and re-read this file plus the current phase file.
That is all Claude needs to get back on track.

Signs your session has lost context:
- Suggests pip instead of uv
- Contradicts Phase 1 decisions made earlier
- Ignores rules it was following 20 messages ago
- Adds complexity you didn't ask for

When you see these: don't keep pushing. Start fresh.
"""
