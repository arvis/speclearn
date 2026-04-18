from pathlib import Path
from typing import Literal, TypedDict

from speclearn.config import IntentType


class PermissionsDict(TypedDict):
    deny: list[str]
    allow: list[str]


class SettingsJson(TypedDict):
    permissions: PermissionsDict


SafetyLevel = Literal["strict", "moderate", "minimal"]


class GateRule(TypedDict):
    deny: list[str]
    allow: list[str]
    description: str
    horror_story: str


GATE_RULES: dict[str, GateRule] = {
    "filesystem": {
        "deny": ["rm -rf", "find . -delete", "shutil.rmtree", "os.remove"],
        "allow": [],
        "description": "Prevent destructive filesystem operations",
        "horror_story": (
            "An overnight agent session deleted the entire src/ directory"
            " while the developer slept."
        ),
    },
    "git": {
        "deny": ["git push --force", "git push -f", "git rebase", "--no-verify"],
        "allow": ["git add", "git commit", "git status", "git diff", "git log"],
        "description": "Protect git history from force operations",
        "horror_story": "Force-push to main overwrote three teammates' work. No backup existed.",
    },
    "database": {
        "deny": ["alembic upgrade head", "DROP TABLE", "TRUNCATE", "DROP DATABASE"],
        "allow": ["alembic revision", "alembic history", "alembic current"],
        "description": "Humans apply migrations, Claude generates them",
        "horror_story": (
            "Claude ran alembic upgrade head on a production database URI that leaked from .env."
        ),
    },
    "external_services": {
        "deny": [],
        "allow": [],
        "description": "No production credentials on local machine",
        "horror_story": (
            "Real Stripe charges were created during local testing because .env had live API keys."
        ),
    },
    "commit_safety": {
        "deny": [],
        "allow": [],
        "description": "Clean working tree before agentic sessions",
        "horror_story": (
            "Mixed uncommitted changes made it impossible to identify "
            "which agent commit broke the build."
        ),
    },
}

_GATE_COVERAGE: dict[SafetyLevel, set[str]] = {
    "strict": {"filesystem", "git", "database", "external_services", "commit_safety"},
    "moderate": {"filesystem", "git", "external_services", "commit_safety"},
    "minimal": {"filesystem"},
}


def get_safety_level(intent: IntentType) -> SafetyLevel:
    if intent in ("product", "portfolio"):
        return "strict"
    if intent == "learning":
        return "moderate"
    return "minimal"


def build_settings_json(
    gates: dict[str, GateRule],
    intent: IntentType,
) -> SettingsJson:
    level = get_safety_level(intent)
    active = _GATE_COVERAGE[level]
    deny: list[str] = []
    allow: list[str] = []
    for gate_name, rule in gates.items():
        if gate_name not in active:
            continue
        for pattern in rule["deny"]:
            deny.append(f"Bash({pattern}*)")
        for pattern in rule["allow"]:
            allow.append(f"Bash({pattern}*)")
    return {"permissions": {"deny": deny, "allow": allow}}


_ENV_ENTRIES = [".env", ".env.local", ".env.*.local"]


def update_gitignore(project_dir: Path) -> None:
    gitignore = project_dir / ".gitignore"
    existing = gitignore.read_text() if gitignore.exists() else ""
    existing_lines = set(existing.splitlines())
    to_add = [e for e in _ENV_ENTRIES if e not in existing_lines]
    if not to_add:
        return
    separator = "\n" if existing and not existing.endswith("\n") else ""
    gitignore.write_text(existing + separator + "\n".join(to_add) + "\n")
