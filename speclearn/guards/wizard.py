import json
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from speclearn.config import IntentType
from speclearn.guards.gates import (
    GATE_RULES,
    GateRule,
    build_settings_json,
    get_safety_level,
    update_gitignore,
)

console = Console()

_ENV_EXAMPLE = """\
# Example environment variables — replace with real values
SECRET_KEY=your-secret-here
DATABASE_URL=postgresql://user:password@localhost/dbname
STRIPE_API_KEY=your-stripe-key-here
ANTHROPIC_API_KEY=your-anthropic-key-here
"""


def _show_gate(gate_name: str, rule: GateRule) -> None:
    console.print(Panel(f"[bold]{gate_name.upper()}[/bold] — {rule['description']}", style="blue"))
    console.print(Panel(f"[yellow]⚠ {rule['horror_story']}[/yellow]", style="yellow"))
    if rule["deny"] or rule["allow"]:
        table = Table("Type", "Pattern", show_header=True)
        for p in rule["deny"]:
            table.add_row("[red]DENY[/red]", p)
        for p in rule["allow"]:
            table.add_row("[green]ALLOW[/green]", p)
        console.print(table)


def run_guard_wizard(intent: IntentType, project_dir: Path) -> Path:
    level = get_safety_level(intent)
    for gate_name, rule in GATE_RULES.items():
        _show_gate(gate_name, rule)
        if level == "strict":
            typer.echo("Gate confirmed (strict mode — cannot skip).")
        else:
            response = typer.prompt("[C]onfirm / [S]kip").strip().lower()
            if response == "s":
                typer.echo(f"Skipped {gate_name}.")
                continue
        typer.echo(f"Gate {gate_name} confirmed.")

    settings = build_settings_json(GATE_RULES, intent)
    settings_dir = project_dir / ".claude"
    settings_dir.mkdir(parents=True, exist_ok=True)
    settings_path = settings_dir / "settings.json"
    settings_path.write_text(json.dumps(settings, indent=2))

    env_example = project_dir / ".env.example"
    if not env_example.exists():
        env_example.write_text(_ENV_EXAMPLE)

    update_gitignore(project_dir)
    return settings_path
