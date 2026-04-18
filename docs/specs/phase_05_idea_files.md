# Phase 05 — Idea File Handling
**Task 1.5 | Tests first**

---

## Goal

Detect, load, and validate the idea file. If missing, generate a
template and exit cleanly. Never crash with FileNotFoundError or
return empty content to a generator.

---

## Files to create

### `speclearn/templates/idea.md.j2`

```jinja2
# Project Idea

## What are you building?
<!-- Describe your project in 2-3 sentences. Be specific. -->


## Who is the primary user?
<!-- Not "everyone". One specific type of person. -->


## Core features (MVP only)
<!--
List 3-5 features maximum. If you list more, the PM role will push back.
- 
- 
- 
-->


## External integrations
<!--
Any third-party APIs, payment providers, auth services, storage?
Each one is a security boundary.
- 
-->


## Priorities
<!-- What matters most — speed, accuracy, cost, user privacy? -->


## Technical constraints
<!--
Are you locked to a specific language, framework, or host?
Any existing systems this must integrate with?
-->
```

### `speclearn/commands/init.py` (partial — idea loading only)

```python
from pathlib import Path
from jinja2 import Environment, PackageLoader


class IdeaError(Exception):
    pass


def find_idea_file(project_dir: Path) -> Path | None:
    """
    Looks for idea.md in project_dir root, then project_dir/.speclearn/.
    Returns the first match or None.
    """
    candidates = [
        project_dir / "idea.md",
        project_dir / ".speclearn" / "idea.md",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def load_idea(path: Path) -> str:
    """
    Reads idea file content. Raises IdeaError if empty or whitespace-only.
    """
    ...


def generate_idea_template(path: Path) -> None:
    """
    Writes idea.md from idea.md.j2 template.
    Raises IdeaError if path already exists — never overwrites.
    """
    ...
```

**Behaviour:**
- `load_idea` strips content and checks length — empty string or whitespace-only raises `IdeaError("Idea file is empty. Fill in .speclearn/idea.md before running speclearn plan.")`
- `generate_idea_template` raises `IdeaError("File already exists: {path}. Delete it first if you want to regenerate.")` if path exists
- Template is rendered via Jinja2 `PackageLoader("speclearn", "templates")`

---

## Tests to write

### `tests/test_idea.py`

```python
import pytest
from pathlib import Path
from speclearn.commands.init import (
    IdeaError, find_idea_file, load_idea, generate_idea_template,
)


# --- find_idea_file ---

def test_finds_root_level_idea(tmp_path):
    (tmp_path / "idea.md").write_text("# My idea")
    assert find_idea_file(tmp_path) == tmp_path / "idea.md"


def test_finds_speclearn_subdir_idea(tmp_path):
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    (spec_dir / "idea.md").write_text("# My idea")
    assert find_idea_file(tmp_path) == spec_dir / "idea.md"


def test_prefers_root_over_subdir(tmp_path):
    (tmp_path / "idea.md").write_text("# Root")
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    (spec_dir / "idea.md").write_text("# Subdir")
    assert find_idea_file(tmp_path) == tmp_path / "idea.md"


def test_returns_none_when_missing(tmp_path):
    assert find_idea_file(tmp_path) is None


# --- load_idea ---

def test_load_returns_content(tmp_path):
    path = tmp_path / "idea.md"
    path.write_text("# My project\nA great idea.")
    assert "great idea" in load_idea(path)


def test_empty_file_raises_idea_error(tmp_path):
    path = tmp_path / "idea.md"
    path.write_text("")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


def test_whitespace_only_raises_idea_error(tmp_path):
    path = tmp_path / "idea.md"
    path.write_text("   \n\n\t  ")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


def test_newlines_only_raises_idea_error(tmp_path):
    path = tmp_path / "idea.md"
    path.write_text("\n\n\n")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


# --- generate_idea_template ---

def test_creates_file_with_template_content(tmp_path):
    path = tmp_path / "idea.md"
    generate_idea_template(path)
    assert path.exists()
    assert "What are you building" in path.read_text()


def test_does_not_overwrite_existing(tmp_path):
    path = tmp_path / "idea.md"
    path.write_text("My existing content")
    with pytest.raises(IdeaError, match="already exists"):
        generate_idea_template(path)
    assert path.read_text() == "My existing content"


def test_template_renders_without_jinja_placeholders(tmp_path):
    path = tmp_path / "idea.md"
    generate_idea_template(path)
    content = path.read_text()
    assert "{{" not in content
    assert "}}" not in content
```

---

## Suggested opening prompt

```
Read tests/test_idea.py and speclearn/templates/idea.md.j2.

Implement find_idea_file(), load_idea(), and generate_idea_template()
in speclearn/commands/init.py.

Key rules:
- load_idea: strip() content before checking — whitespace-only is empty
- generate_idea_template: refuse to overwrite, raise IdeaError not OSError
- Template rendering: use PackageLoader("speclearn", "templates"),
  get_template("idea.md.j2"), render()

Run failing tests first.
```

---

## Done criteria

- [ ] All idea file tests pass
- [ ] Template renders — no raw `{{` or `}}` in output
- [ ] `load_idea` treats whitespace-only as empty
- [ ] `generate_idea_template` never overwrites silently
- [ ] `IdeaError` messages include actionable hints
- [ ] Ruff and pyright pass

---

## OWASP

- **A03 Injection**: `load_idea` returns raw Markdown content. Downstream code must not `eval` or `exec` it. When Jinja2 rendering is added in generators, do not pass idea content as a template — always treat it as data.

---

## Commit

```
feat(init): idea file detection, loading, and template generation
```
