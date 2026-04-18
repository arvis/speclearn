from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult, parse_verdict

_QUESTIONS = [
    "Who is the primary user?",
    "What does success look like in 3 months?",
    "What are you explicitly NOT building?",
    "What is the simplest version that delivers value?",
]

_PROMPT = """\
You are a PM evaluating a project idea for scope and clarity.

Project idea:
{idea_text}

Evaluate whether the idea clearly answers all of these questions:
{questions}

Verdict rules:
- BLOCKED: scope is undefined or unbounded (e.g. "users" not "X type of user")
- CHALLENGED: partially scoped — missing one of the above answers
- CLEARED: all four questions answered concretely

Respond with the verdict on a line by itself (BLOCKED, CHALLENGED, or CLEARED),
then explain your reasoning and list any concerns."""


class PMRole(BaseRole):
    name = "PM"
    description = "Validates scope and user definition"
    intent_applicability: ClassVar[list[IntentType]] = ["product", "portfolio"]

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
