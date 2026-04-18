from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from speclearn.roles.base import RoleResult, Verdict

console = Console()

ROLE_ICONS: dict[str, str] = {
    "Researcher": "🔍",
    "PM": "📋",
    "Devil": "😈",
    "Architect": "🏗",
    "Security": "🔒",
    "Portfolio": "🎨",
}

VERDICT_STYLES: dict[Verdict, str] = {
    "cleared": "green",
    "challenged": "yellow",
    "blocked": "red",
}

VERDICT_LABELS: dict[Verdict, str] = {
    "cleared": "✓ CLEARED",
    "challenged": "⚡ CHALLENGED",
    "blocked": "✗ BLOCKED",
}


def print_role_result(result: RoleResult) -> None:
    style = VERDICT_STYLES.get(result.verdict, "white")
    label = VERDICT_LABELS.get(result.verdict, result.verdict.upper())
    icon = ROLE_ICONS.get(result.role_name, "")
    title = f"{icon} {result.role_name}" if icon else result.role_name

    body_parts: list[str] = []
    if result.summary:
        body_parts.append(result.summary)
    if result.concerns:
        body_parts.append("Concerns:")
        for concern in result.concerns:
            body_parts.append(f"  • {concern}")
    body = "\n".join(body_parts) if body_parts else label

    panel_title = f"[bold]{title}[/bold] — [{style}]{label}[/{style}]"
    console.print(Panel(f"[{style}]{body}[/{style}]", title=panel_title))


def print_token_estimate(estimate: object) -> None:
    from speclearn.tokens.estimator import CostEstimate

    if not isinstance(estimate, CostEstimate):
        console.print(str(estimate))
        return

    table = Table(title="Token estimate", show_header=True, header_style="bold blue")
    table.add_column("Item")
    table.add_column("Tokens", justify="right")
    table.add_column("Cost (USD)", justify="right")

    usd_per = 9.0 / 1_000_000
    table.add_row(
        "Spec generation",
        f"{estimate.spec_tokens:,}",
        f"${estimate.spec_tokens * usd_per:.4f}",
    )
    if estimate.learn_tokens:
        table.add_row(
            "LEARN.md (x8)",
            f"{estimate.learn_tokens:,}",
            f"${estimate.learn_tokens * usd_per:.4f}",
        )
    table.add_row(
        "[bold]Total[/bold]",
        f"[bold]{estimate.total_tokens:,}[/bold]",
        f"[bold]${estimate.approx_usd:.4f}[/bold]",
    )
    console.print(table)


def print_file_tree(base_dir: Path, files: list[Path]) -> None:
    tree = Tree(f"[bold]{base_dir.name}/[/bold]")
    for f in sorted(files):
        tree.add(f.relative_to(base_dir).as_posix())
    console.print(tree)


def print_guard_warning(level: str) -> None:
    if level == "hard":
        console.print(
            Panel(
                "[red]speclearn guard has not been run.\n\n"
                "Real incidents that happened without gates:\n"
                "  - Repo wiped by overnight agentic session\n"
                "  - Production database migrated incorrectly\n"
                "  - Real payment API called during testing[/red]",
                title="[bold red]⛔ Guard not run[/bold red]",
                border_style="bold red",
            )
        )
    else:
        console.print(
            Panel(
                "[yellow]You skipped speclearn guard.\n\n"
                "Claude Code has unrestricted access to your filesystem, git, "
                "and any credentials in your .env.[/yellow]",
                title="[bold yellow]⚠ Guard not run[/bold yellow]",
                border_style="yellow",
            )
        )


def print_error(message: str, hint: str = "") -> None:
    body = message
    if hint:
        body += f"\n\nHint: {hint}"
    console.print(
        Panel(f"[red]{body}[/red]", title="[bold red]Error[/bold red]", border_style="red")
    )


def print_success(message: str) -> None:
    console.print(Panel(f"[green]{message}[/green]", border_style="green"))
