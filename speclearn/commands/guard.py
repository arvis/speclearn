from pathlib import Path
from typing import Literal

import typer

from speclearn.config import IntentType
from speclearn.guards.wizard import run_guard_wizard
from speclearn.state import is_guard_complete, load_state, save_state

WarningLevel = Literal["none", "soft", "hard"]

SOFT_CONFIRM_PHRASE = "ACCEPT"
HARD_CONFIRM_PHRASE = "I UNDERSTAND THE RISKS"

_SOFT_WARNING = """\
⚠ You skipped speclearn guard.

This means Claude Code has unrestricted access to:
  - Your entire filesystem
  - Git (including force push)
  - Any database connection in your .env
  - External APIs with real credentials

For a learning project this may be fine.
Type ACCEPT to continue, or run: speclearn guard"""

_HARD_WARNING = """\
⛔ speclearn guard has not been run.

For a product project this is not recommended.
Real incidents that happened without gates:
  - Repo wiped by overnight agentic session
  - Production database migrated incorrectly
  - Real payment API called during testing

You can continue but you accept full responsibility
for any data loss or irreversible actions.

Type: I UNDERSTAND THE RISKS to continue anyway
Or run: speclearn guard (5 minutes)"""


def check_guard_status(state_path: Path, intent: IntentType) -> WarningLevel:
    if is_guard_complete(state_path):
        return "none"
    if intent in ("product", "portfolio"):
        return "hard"
    return "soft"


def show_guard_warning(level: WarningLevel, intent: IntentType) -> bool:  # noqa: ARG001
    if level == "none":
        return True
    if level == "hard":
        typer.echo(_HARD_WARNING)
        response = input("Your input: ")
        return response == HARD_CONFIRM_PHRASE
    typer.echo(_SOFT_WARNING)
    response = input("Your input: ")
    return response == SOFT_CONFIRM_PHRASE


def guard(
    project_dir: Path = typer.Option(Path("."), help="Project root directory"),
) -> None:
    spec_dir = project_dir / ".speclearn"
    state_path = spec_dir / "state.json"

    if is_guard_complete(state_path):
        typer.echo("⚠ Guard has already been run for this project.")
        confirm = typer.prompt("Reset and run again? [y/N]").strip().lower()
        if confirm != "y":
            raise typer.Exit(0)

    settings_path = run_guard_wizard("product", project_dir)
    typer.echo(f"✓ Settings written to {settings_path}")

    spec_dir.mkdir(parents=True, exist_ok=True)
    state = load_state(state_path)
    state.guard_completed = True
    save_state(state, state_path)
    typer.echo("✓ Guard complete.")
