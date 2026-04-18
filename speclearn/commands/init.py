from pathlib import Path

from jinja2 import Environment, PackageLoader


class IdeaError(Exception):
    pass


def find_idea_file(project_dir: Path) -> Path | None:
    candidates = [
        project_dir / "idea.md",
        project_dir / ".speclearn" / "idea.md",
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
