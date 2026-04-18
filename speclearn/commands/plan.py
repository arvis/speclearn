import datetime
import json
from dataclasses import asdict
from pathlib import Path

import typer
from jinja2 import Environment, PackageLoader
from rich.table import Table

from speclearn.commands.guard import check_guard_status, show_guard_warning
from speclearn.config import IntentType, SpeclearnConfig, config_exists, save_config
from speclearn.output import console, print_role_result
from speclearn.providers.base import BaseProvider
from speclearn.roles.architect import ArchitectRole
from speclearn.roles.base import BaseRole, RoleResult
from speclearn.roles.devil import DevilRole
from speclearn.roles.pm import PMRole
from speclearn.roles.portfolio import PortfolioRole
from speclearn.roles.researcher import ResearcherRole
from speclearn.roles.security import SecurityRole
from speclearn.state import is_plan_cleared, load_state, save_state

INTENT_CHOICES: dict[str, tuple[str, str]] = {
    "1": ("product", "Building something real for users"),
    "2": ("portfolio", "Demonstrating skills to employers"),
    "3": ("learning", "Practicing a new framework or concept"),
    "4": ("fun", "A side project with no stakes"),
}

SPECLEARN_DIR = ".speclearn"

ROLE_MATRIX: dict[str, list[type[BaseRole]]] = {
    "product": [ResearcherRole, PMRole, DevilRole, ArchitectRole, SecurityRole],
    "portfolio": [PortfolioRole, PMRole, DevilRole, ArchitectRole],
    "learning": [ArchitectRole, SecurityRole],
    "fun": [ArchitectRole],
}


def get_provider() -> BaseProvider:
    from speclearn.providers.claude import ClaudeProvider

    return ClaudeProvider()


def save_role_results(results: list[RoleResult], path: Path) -> None:
    path.write_text(json.dumps([asdict(r) for r in results], indent=2))


def _display_role_result(result: RoleResult) -> None:
    print_role_result(result)


def _prompt_user_response(role_name: str) -> str:
    console.print(f"\n[yellow]{role_name} has challenges. Please respond:[/yellow]")
    return typer.prompt("Your response")


def _write_idea_template(path: Path) -> None:
    env = Environment(loader=PackageLoader("speclearn", "templates"), autoescape=False)
    template = env.get_template("idea.md.j2")
    path.write_text(template.render())


def _prompt_user_revise_idea(role_name: str, concerns: list[str], summary: str = "") -> str:
    console.print(f"\n[red]{role_name} blocked your plan.[/red]")
    if concerns:
        for concern in concerns:
            console.print(f"  • {concern}")
    elif summary:
        console.print(summary[:600])
    console.print("Please revise your idea to address these concerns.")
    return typer.prompt("Revised idea")


def plan(
    project_dir: Path = typer.Option(Path("."), help="Project root"),
    provider: str = typer.Option("claude", help="LLM provider"),
    stack: str = typer.Option("fastapi", help="Technology stack"),
) -> None:
    speclearn_dir = project_dir / SPECLEARN_DIR
    state_path = speclearn_dir / "state.json"

    if config_exists(speclearn_dir / "config.yml") and is_plan_cleared(state_path):
        console.print(
            "[yellow]A cleared plan already exists. Running plan again will override it.[/yellow]"
        )
        confirm = typer.prompt("Continue? [Y/N]").strip().upper()
        if confirm != "Y":
            raise typer.Exit(0)

    intent_table = Table(title="Project intent", show_header=True, header_style="bold blue")
    intent_table.add_column("#", style="bold")
    intent_table.add_column("Intent")
    intent_table.add_column("Description")
    for key, (intent_name, desc) in INTENT_CHOICES.items():
        intent_table.add_row(key, intent_name, desc)
    console.print(intent_table)

    state_for_intent = load_state(state_path)
    saved_intent: IntentType | None = (
        state_for_intent.guard_intent  # type: ignore[assignment]
        if state_for_intent.guard_intent
        else None
    )

    intent_value: str | None = None
    if saved_intent:
        intent_value = saved_intent
        console.print(f"\n[blue]Using intent from guard: {intent_value}[/blue]")
    else:
        while intent_value is None:
            choice = typer.prompt("\nChoose [1-4]").strip()
            if choice in INTENT_CHOICES:
                intent_value = INTENT_CHOICES[choice][0]
            else:
                typer.echo(f"Invalid choice: {choice}. Please enter 1, 2, 3, or 4.")

    guard_level = check_guard_status(state_path, intent_value)  # type: ignore[arg-type]
    if guard_level != "none":
        if not show_guard_warning(guard_level, intent_value):  # type: ignore[arg-type]
            raise typer.Exit(1)

    speclearn_dir.mkdir(parents=True, exist_ok=True)
    (speclearn_dir / "plan").mkdir(exist_ok=True)
    (speclearn_dir / "phases").mkdir(exist_ok=True)

    config = SpeclearnConfig(
        stack=stack,  # type: ignore[arg-type]
        provider=provider,  # type: ignore[arg-type]
        intent=intent_value,  # type: ignore[arg-type]
    )
    save_config(config, speclearn_dir / "config.yml")
    console.print(f"\n[green]Config saved. Intent: {intent_value}[/green]")

    idea_path = speclearn_dir / "idea.md"
    if not idea_path.exists():
        _write_idea_template(idea_path)
        console.print(
            "[green]Created .speclearn/idea.md[/green] — fill it in and run speclearn plan again."
        )
        raise typer.Exit(0)

    idea_text = idea_path.read_text()
    if not idea_text.strip():
        console.print(
            "[red]Error: .speclearn/idea.md is empty. Fill it in before running plan.[/red]"
        )
        raise typer.Exit(1)

    roles = ROLE_MATRIX.get(intent_value, [])
    previous_results: list[RoleResult] = []

    llm_provider = get_provider()

    for RoleClass in roles:
        role = RoleClass()
        while True:
            result = role.run(idea_text, previous_results, llm_provider)
            _display_role_result(result)

            if result.verdict == "cleared":
                previous_results.append(result)
                break
            elif result.verdict == "challenged":
                response = _prompt_user_response(role.name)
                idea_text = idea_text + f"\n\n## Response to {role.name}\n{response}"
            elif result.verdict == "blocked":
                response = _prompt_user_revise_idea(role.name, result.concerns, result.summary)
                idea_text = idea_text + f"\n\n## Revised idea after {role.name}\n{response}"

    save_role_results(previous_results, speclearn_dir / "plan" / "role_results.json")

    cleared_data = {"cleared_at": datetime.datetime.now(datetime.UTC).isoformat()}
    (speclearn_dir / "plan" / "cleared.json").write_text(json.dumps(cleared_data))

    state = load_state(state_path)
    state.plan_cleared = True
    save_state(state, state_path)

    console.print("\n[green]Plan cleared. Run `speclearn init` to generate your spec.[/green]")
