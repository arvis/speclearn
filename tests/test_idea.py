from pathlib import Path

import pytest

from speclearn.commands.init import IdeaError, find_idea_file, generate_idea_template, load_idea


def test_finds_root_level_idea(tmp_path: Path) -> None:
    (tmp_path / "idea.md").write_text("# My idea")
    assert find_idea_file(tmp_path) == tmp_path / "idea.md"


def test_finds_speclearn_subdir_idea(tmp_path: Path) -> None:
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    (spec_dir / "idea.md").write_text("# My idea")
    assert find_idea_file(tmp_path) == spec_dir / "idea.md"


def test_prefers_root_over_subdir(tmp_path: Path) -> None:
    (tmp_path / "idea.md").write_text("# Root")
    spec_dir = tmp_path / ".speclearn"
    spec_dir.mkdir()
    (spec_dir / "idea.md").write_text("# Subdir")
    assert find_idea_file(tmp_path) == tmp_path / "idea.md"


def test_returns_none_when_missing(tmp_path: Path) -> None:
    assert find_idea_file(tmp_path) is None


def test_load_returns_content(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    path.write_text("# My project\nA great idea.")
    assert "great idea" in load_idea(path)


def test_empty_file_raises_idea_error(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    path.write_text("")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


def test_whitespace_only_raises_idea_error(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    path.write_text("   \n\n\t  ")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


def test_newlines_only_raises_idea_error(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    path.write_text("\n\n\n")
    with pytest.raises(IdeaError, match="empty"):
        load_idea(path)


def test_creates_file_with_template_content(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    generate_idea_template(path)
    assert path.exists()
    assert "What are you building" in path.read_text()


def test_does_not_overwrite_existing(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    path.write_text("My existing content")
    with pytest.raises(IdeaError, match="already exists"):
        generate_idea_template(path)
    assert path.read_text() == "My existing content"


def test_template_renders_without_jinja_placeholders(tmp_path: Path) -> None:
    path = tmp_path / "idea.md"
    generate_idea_template(path)
    content = path.read_text()
    assert "{{" not in content
    assert "}}" not in content
