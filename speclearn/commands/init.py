import json
from pathlib import Path

import typer
from jinja2 import Environment, PackageLoader

from speclearn.config import SpeclearnConfig, load_config
from speclearn.generators.claude_gen import generate_claude_md
from speclearn.generators.learn_gen import generate_learn
from speclearn.generators.phase_gen import generate_phases
from speclearn.generators.plan_gen import generate_plan
from speclearn.generators.rules_gen import generate_rules
from speclearn.providers.base import BaseProvider
from speclearn.stacks.fastapi import FastAPIStack
from speclearn.state import is_plan_cleared, load_state, save_state
from speclearn.tokens.estimator import estimate_generation_cost, format_cost_summary

SPECLEARN_DIR = ".speclearn"


class IdeaError(Exception):
    pass


def find_idea_file(project_dir: Path) -> Path | None:
    candidates = [
        project_dir / "idea.md",
        project_dir / SPECLEARN_DIR / "idea.md",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def load_idea(path: Path) -> str:
    content = path.read_text()
    if not content.strip():
        raise IdeaError(
            "Idea file is empty. Fill in .speclearn/idea.md before running speclearn plan."
        )
    return content


def generate_idea_template(path: Path) -> None:
    if path.exists():
        raise IdeaError(
            f"File already exists: {path}. Delete it first if you want to regenerate."
        )
    env = Environment(loader=PackageLoader("speclearn", "templates"), autoescape=False)
    template = env.get_template("idea.md.j2")
    path.write_text(template.render())


def get_provider(config: SpeclearnConfig) -> BaseProvider:
    from speclearn.providers.claude import ClaudeProvider

    del config
    return ClaudeProvider()


def init(
    project_dir: Path = typer.Option(Path("."), help="Project root"),
    learn: bool = typer.Option(False, "--learn", help="Generate LEARN.md per phase"),
    lean: bool = typer.Option(False, "--lean", help="Minimal token mode"),
) -> None:
    speclearn_dir = project_dir / SPECLEARN_DIR
    state_path = speclearn_dir / "state.json"

    if not is_plan_cleared(state_path):
        typer.echo(
            "Error: plan has not been cleared. Run `speclearn plan` first.",
            err=True,
        )
        raise typer.Exit(1)

    if lean and learn:
        typer.echo("Warning: --lean and --learn both set. Using --learn; --lean ignored.")
        lean = False

    idea_path = find_idea_file(project_dir)
    if idea_path is None:
        typer.echo("Error: idea file not found. Create .speclearn/idea.md first.", err=True)
        raise typer.Exit(1)
    idea_text = load_idea(idea_path)

    role_results_path = speclearn_dir / "plan" / "role_results.json"
    role_results_data: list[object] = []
    if role_results_path.exists():
        role_results_data = json.loads(role_results_path.read_text())

    from speclearn.roles.base import RoleResult

    role_results = [
        RoleResult(
            role_name=str(r["role_name"]),  # type: ignore[index]
            verdict=r["verdict"],  # type: ignore[index,arg-type]
            summary=str(r.get("summary", "")),  # type: ignore[union-attr]
        )
        for r in role_results_data
    ]

    config = load_config(speclearn_dir / "config.yml")
    provider = get_provider(config)
    stack = FastAPIStack()

    estimate = estimate_generation_cost(idea_text, stack.name, learn, provider)
    typer.echo(format_cost_summary(estimate))

    confirm = typer.prompt("Generate spec? [Y/n]").strip().lower()
    if confirm not in ("y", "yes", ""):
        typer.echo("Aborted.")
        raise typer.Exit(0)

    plan_text = generate_plan(idea_text, stack, role_results, provider)
    (speclearn_dir / "PLAN.md").write_text(plan_text, encoding="utf-8")
    typer.echo("PLAN.md")

    rules_text = generate_rules(idea_text, stack, provider)
    (speclearn_dir / "RULES.md").write_text(rules_text, encoding="utf-8")
    typer.echo("RULES.md")

    claude_md_text = generate_claude_md(idea_text, stack, config)
    (project_dir / "CLAUDE.md").write_text(claude_md_text, encoding="utf-8")
    typer.echo("CLAUDE.md (project root)")

    phases_dir = speclearn_dir / "phases"
    phases_dir.mkdir(exist_ok=True)
    phase_contents = generate_phases(plan_text, stack)
    for i, content in enumerate(phase_contents, start=1):
        (phases_dir / f"phase_{i}.md").write_text(content, encoding="utf-8")
    typer.echo(f"{len(phase_contents)} phase files")

    if learn:
        learn_dir = speclearn_dir / "learn"
        learn_dir.mkdir(exist_ok=True)
        for i in range(1, stack.phase_count + 1):
            learn_content = generate_learn(i, stack, plan_text, provider)
            (learn_dir / f"phase_{i}_LEARN.md").write_text(learn_content, encoding="utf-8")
        typer.echo(f"{stack.phase_count} LEARN.md files")

    state = load_state(state_path)
    state.current_phase = 1
    save_state(state, state_path)

    typer.echo("\n✓ Spec generated. Start with .speclearn/phases/phase_1.md")
