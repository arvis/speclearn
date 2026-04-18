import datetime
import json
from dataclasses import asdict
from pathlib import Path

import typer

from speclearn.commands.guard import check_guard_status, show_guard_warning
from speclearn.config import SpeclearnConfig, config_exists, save_config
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


def save_role_results(results: list[RoleResult], path: Path) -> None:
    path.write_text(json.dumps([asdict(r) for r in results], indent=2))


def _display_role_result(result: RoleResult) -> None:
    verdict_symbol = {"cleared": "✓", "challenged": "⚠", "blocked": "⛔"}.get(result.verdict, "?")
    typer.echo(f"\n[{result.role_name}] {verdict_symbol} {result.verdict.upper()}")
    if result.summary:
        typer.echo(result.summary)
    if result.concerns:
        typer.echo("Concerns:")
        for concern in result.concerns:
            typer.echo(f"  • {concern}")


def _prompt_user_response(role_name: str) -> str:
    typer.echo(f"\n{role_name} has challenges. Please respond:")
    return typer.prompt("Your response")


def _prompt_user_revise_idea(role_name: str, concerns: list[str]) -> str:
    typer.echo(f"\n{role_name} blocked your plan. Concerns:")
    for concern in concerns:
        typer.echo(f"  • {concern}")
    typer.echo("Please revise your idea to address these concerns.")
    return typer.prompt("Revised idea")


def plan(
    project_dir: Path = typer.Option(Path("."), help="Project root"),
    provider: str = typer.Option("claude", help="LLM provider"),
    stack: str = typer.Option("fastapi", help="Technology stack"),
) -> None:
    speclearn_dir = project_dir / SPECLEARN_DIR
    state_path = speclearn_dir / "state.json"

    if config_exists(speclearn_dir / "config.yml") and is_plan_cleared(state_path):
        typer.echo("⚠ A cleared plan already exists. Running plan again will override it.")
        confirm = typer.prompt("Continue? [Y/N]").strip().upper()
        if confirm != "Y":
            raise typer.Exit(0)

    typer.echo("\nWhat is the intent of this project?\n")
    for key, (_, desc) in INTENT_CHOICES.items():
        typer.echo(f"  {key}. {desc}")

    intent_value: str | None = None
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
    typer.echo(f"\n✓ Config saved. Intent: {intent_value}")

    idea_path = speclearn_dir / "idea.md"
    if not idea_path.exists():
        typer.echo("Next: create .speclearn/idea.md then run speclearn plan again.")
        return

    idea_text = idea_path.read_text()
    if not idea_text.strip():
        typer.echo("Error: .speclearn/idea.md is empty. Fill it in before running plan.")
        raise typer.Exit(1)

    roles = ROLE_MATRIX.get(intent_value, [])
    previous_results: list[RoleResult] = []

    from speclearn.providers.claude import ClaudeProvider

    llm_provider = ClaudeProvider()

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
                response = _prompt_user_revise_idea(role.name, result.concerns)
                idea_text = idea_text + f"\n\n## Revised idea after {role.name}\n{response}"

    save_role_results(previous_results, speclearn_dir / "plan" / "role_results.json")

    cleared_data = {"cleared_at": datetime.datetime.now(datetime.UTC).isoformat()}
    (speclearn_dir / "plan" / "cleared.json").write_text(json.dumps(cleared_data))

    state = load_state(state_path)
    state.plan_cleared = True
    save_state(state, state_path)

    typer.echo("\n✓ Plan cleared. Run `speclearn init` to generate your spec.")
