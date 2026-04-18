from pathlib import Path
from typing import Literal

import typer
from rich.panel import Panel
from rich.table import Table

from speclearn.config import IntentType
from speclearn.guards.wizard import run_guard_wizard
from speclearn.output import console
from speclearn.state import is_guard_complete, load_state, save_state

_INTENT_CHOICES: dict[str, tuple[str, IntentType]] = {
    "1": ("Product — building for real users", "product"),
    "2": ("Portfolio — demonstrating skills", "portfolio"),
    "3": ("Learning — practicing a framework", "learning"),
    "4": ("Fun — side project, no stakes", "fun"),
}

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
        console.print(
            Panel(
                f"[red]{_HARD_WARNING}[/red]",
                title="[bold red]⛔ Guard not run[/bold red]",
                border_style="bold red",
            )
        )
        response = input("Your input: ")
        return response == HARD_CONFIRM_PHRASE
    console.print(
        Panel(
            f"[yellow]{_SOFT_WARNING}[/yellow]",
            title="[bold yellow]⚠ Guard not run[/bold yellow]",
            border_style="yellow",
        )
    )
    response = input("Your input: ")
    return response == SOFT_CONFIRM_PHRASE


def guard(
    project_dir: Path = typer.Option(Path("."), help="Project root directory"),
) -> None:
    spec_dir = project_dir / ".speclearn"
    state_path = spec_dir / "state.json"

    if is_guard_complete(state_path):
        console.print("[yellow]Guard has already been run for this project.[/yellow]")
        confirm = typer.prompt("Reset and run again? [y/N]").strip().lower()
        if confirm != "y":
            raise typer.Exit(0)

    intent_table = Table(title="Project intent", show_header=True, header_style="bold blue")
    intent_table.add_column("#", style="bold")
    intent_table.add_column("Intent")
    for key, (desc, _) in _INTENT_CHOICES.items():
        intent_table.add_row(key, desc)
    console.print(intent_table)

    intent_value: IntentType | None = None
    while intent_value is None:
        choice = typer.prompt("Choose intent [1-4]").strip()
        if choice in _INTENT_CHOICES:
            intent_value = _INTENT_CHOICES[choice][1]
        else:
            typer.echo("Invalid. Enter 1, 2, 3, or 4.")

    settings_path = run_guard_wizard(intent_value, project_dir)
    console.print(f"[green]Settings written to {settings_path}[/green]")

    spec_dir.mkdir(parents=True, exist_ok=True)
    state = load_state(state_path)
    state.guard_completed = True
    state.guard_intent = intent_value
    save_state(state, state_path)
    console.print(
        Panel(
            "[green]Guard complete.[/green]",
            title="[bold]speclearn guard[/bold]",
            border_style="green",
        )
    )
