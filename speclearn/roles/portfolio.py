from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult

GENERIC_PATTERNS = [
    "todo app",
    "todo list",
    "task manager",
    "blog",
    "blog platform",
    "crud api",
    "rest api",
    "social media",
    "twitter clone",
    "instagram clone",
    "weather app",
    "url shortener",
    "e-commerce",
    "shopping cart",
    "chat app",
]

_GIT_CONCERN = "Your git history and commit messages matter as much as the code."


class PortfolioRole(BaseRole):
    name = "Portfolio"
    description = "Detects generic project patterns and suggests differentiators"
    intent_applicability: ClassVar[list[IntentType]] = ["portfolio"]

    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],  # noqa: ARG002
        provider: BaseProvider,  # noqa: ARG002
    ) -> RoleResult:
        text_lower = idea_text.lower()
        matched = [p for p in GENERIC_PATTERNS if p in text_lower]
        score = min(10, len(matched) * 3)

        concerns: list[str] = [_GIT_CONCERN]
        if matched:
            concerns.insert(
                0,
                f"Your idea matches generic portfolio patterns: {', '.join(matched)}. "
                f"Genericness score: {score}/10.",
            )
        if score >= 5:
            concerns.append(
                "Consider adding a technical differentiator: "
                "unusual stack choice, interesting constraint, novel data source."
            )

        return RoleResult(
            role_name=self.name,
            verdict="cleared",
            summary=f"Genericness score: {score}/10. Patterns matched: {matched or 'none'}.",
            concerns=concerns,
        )
