from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult, parse_verdict

_QUESTIONS = [
    "What data does this system store, and who owns it?",
    "What is the impact if this data is breached?",
    "Where are the trust boundaries?",
    "Are there any compliance requirements?",
]

_PROMPT = """\
You are a Security Reviewer evaluating the security posture of a project idea.

Project idea:
{idea_text}

Evaluate the security considerations:
{questions}

Verdict rules:
- BLOCKED: personal or financial data with no stated security plan
- CHALLENGED: unclear trust boundaries or incomplete data inventory
- CLEARED: all four answered with appropriate depth

Respond with the verdict on a line by itself (BLOCKED, CHALLENGED, or CLEARED),
then explain your security concerns and recommendations."""


class SecurityRole(BaseRole):
    name = "Security"
    description = "Reviews data handling, trust boundaries, and compliance"
    intent_applicability: ClassVar[list[IntentType]] = [
        "product",
        "portfolio",
        "learning",
    ]

    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],  # noqa: ARG002
        provider: BaseProvider,
    ) -> RoleResult:
        questions_text = "\n".join(f"{i + 1}. {q}" for i, q in enumerate(_QUESTIONS))
        prompt = _PROMPT.format(idea_text=idea_text, questions=questions_text)
        response = provider.generate(prompt)
        verdict = parse_verdict(response)
        return RoleResult(
            role_name=self.name,
            verdict=verdict,
            questions_asked=_QUESTIONS,
            summary=response[:500],
        )
