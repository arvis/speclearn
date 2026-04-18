from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult, parse_verdict

_QUESTIONS = [
    "Why would someone use this instead of an existing solution?",
    "What is the most likely way this fails in the first month?",
    "What is your most confident assumption that could be wrong?",
]

_PROMPT = """\
You are a Devil's Advocate stress-testing a project idea.

Project idea:
{idea_text}

Challenge the developer on these points:
{questions}

Verdict rules:
- BLOCKED: developer cannot defend a core assumption when challenged
- CHALLENGED: weak answer to one question — needs strengthening
- CLEARED: all three defended with concrete reasoning

Respond with the verdict on a line by itself (BLOCKED, CHALLENGED, or CLEARED),
then explain your challenges and what would make you change your verdict."""


class DevilRole(BaseRole):
    name = "Devil's Advocate"
    description = "Stress-tests assumptions and challenges weak reasoning"
    intent_applicability: ClassVar[list[IntentType]] = ["product", "portfolio", "learning"]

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
