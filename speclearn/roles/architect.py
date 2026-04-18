from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult, parse_verdict

_QUESTIONS = [
    "What is the hardest technical problem in this project?",
    "What external integrations carry the most risk?",
    "What decisions will be hardest to reverse after Phase 1?",
    "What are the known unknowns?",
]

_QUESTIONS_LEARNING = [
    "What do you want to learn from this technically?",
    "What is the hardest new concept you will encounter?",
    "What existing knowledge can you build on?",
    "What decisions will be hardest to reverse after Phase 1?",
]

_PROMPT = """\
You are a Software Architect evaluating the technical soundness of a project idea.

Project idea:
{idea_text}

Evaluate the technical feasibility by examining:
{questions}

Verdict rules:
- BLOCKED: critical unknown that makes the project not buildable as stated
- CHALLENGED: risky decision not acknowledged — developer should address it
- CLEARED: knowns and unknowns identified; risks acknowledged

Respond with the verdict on a line by itself (BLOCKED, CHALLENGED, or CLEARED),
then explain your technical concerns."""


class ArchitectRole(BaseRole):
    name = "Architect"
    description = "Evaluates technical feasibility and identifies risky decisions"
    intent_applicability: ClassVar[list[IntentType]] = [
        "product",
        "portfolio",
        "learning",
        "fun",
    ]

    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],  # noqa: ARG002
        provider: BaseProvider,
    ) -> RoleResult:
        is_learning = "learning" in idea_text.lower()
        questions = _QUESTIONS_LEARNING if is_learning else _QUESTIONS
        questions_text = "\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions))
        prompt = _PROMPT.format(idea_text=idea_text, questions=questions_text)
        response = provider.generate(prompt)
        verdict = parse_verdict(response)
        return RoleResult(
            role_name=self.name,
            verdict=verdict,
            questions_asked=questions,
            summary=response[:500],
        )
