# Phase 11 — Terminal Output Polish
**Task 1.11 | No tests — visual only**

---

## Goal

Consistent, professional rich output across all commands. The terminal
is the product interface — it must communicate clearly and look like
a tool that takes safety seriously.

---

## Design system

All output uses `rich`. No plain `print()` anywhere in commands.
Import the console at module level:

```python
from rich.console import Console
console = Console()
```

### Colour semantics

| Colour | Meaning |
|--------|---------|
| `green` | Success, cleared, done |
| `yellow` | Warning, challenged, caution |
| `red` | Error, blocked, danger |
| `blue` | Information, progress |
| `bold` | Headers, key values |

### Panel style

All major status messages use a `rich.panel.Panel`:

```python
from rich.panel import Panel
console.print(Panel("[green]✓ Plan cleared[/green]", title="speclearn plan"))
```

---

## What to add per command

### `speclearn guard`

- Header panel: "speclearn guard — gate setup wizard"
- Each gate: rich `Table` with deny/allow columns
- Horror story: yellow `Panel` with border
- Confirmation prompt inline
- After completion: green panel with created files list

### `speclearn plan`

- Intent menu: rich `Table` with number, intent, description columns
- Role header: bold panel with role name + icon
  - Researcher: `🔍`
  - PM: `📋`
  - Devil's Advocate: `😈`
  - Architect: `🏗`
  - Security: `🔒`
  - Portfolio: `🎨`
- Verdict display:
  - `[green]✓ CLEARED[/green]` — green panel
  - `[yellow]⚡ CHALLENGED[/yellow]` — yellow panel with concerns list
  - `[red]✗ BLOCKED[/red]` — red panel with concerns list
- Progress indicator between roles: `rich.progress.Progress`

### `speclearn init`

- Token estimate: `rich.table.Table` with rows:
  ```
  Spec generation    ~2,400 tokens    $0.04
  LEARN.md (×8)      ~9,600 tokens    $0.17
  Total              ~12,000 tokens   $0.21
  ```
- Confirmation prompt: `[Y/n]`
- Generation progress: `Progress` bar with phase names
- After completion: `rich.tree.Tree` showing created files:
  ```
  .speclearn/
  ├── PLAN.md
  ├── RULES.md
  └── phases/
      ├── phase_1.md
      ├── phase_2.md
      └── ...
  ```

### Guard warnings (all commands)

Soft warning: yellow `Panel` with border style `"yellow"`
Hard warning: red `Panel` with border style `"bold red"`

---

## Helper module

Create `speclearn/output.py` with shared display helpers:

```python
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


def print_role_result(result: RoleResult) -> None: ...
def print_token_estimate(estimate: object) -> None: ...
def print_file_tree(base_dir: Path, files: list[Path]) -> None: ...
def print_guard_warning(level: str) -> None: ...
def print_error(message: str, hint: str = "") -> None: ...
def print_success(message: str) -> None: ...
```

---

## Suggested opening prompt

```
Read docs/specs/phase_11_terminal_output.md.

Create speclearn/output.py with the helper functions listed. Then update
speclearn/commands/guard.py, plan.py, and init.py to use them — replace
all print() calls with console.print() and Panel/Table/Tree as specified.

No new tests needed. Verify visually by running:
  uv run speclearn --help
  uv run speclearn guard --help
  uv run speclearn plan --help
```

---

## Done criteria

- [ ] No bare `print()` in any command file
- [ ] All verdicts use green/yellow/red panel colours
- [ ] Role headers include the correct icon
- [ ] Token estimate shown as table before generation
- [ ] File tree shown after `speclearn init` completes
- [ ] Guard warnings use appropriate panel style (yellow/red)
- [ ] `speclearn --help` output looks clean and professional

---

## OWASP

No security implications — display only.

---

## Commit

```
feat(output): rich terminal output across all commands
```
