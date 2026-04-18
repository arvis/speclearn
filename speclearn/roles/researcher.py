from typing import ClassVar

from speclearn.config import IntentType
from speclearn.providers.base import BaseProvider
from speclearn.roles.base import BaseRole, RoleResult, parse_verdict

_PROMPT = """\
You are a Researcher evaluating a project idea. Assess whether the developer can articulate
clear differentiation from existing tools and solutions in this space.

Project idea:
{idea_text}

Questions to evaluate:
1. Does this duplicate an existing well-known tool with no stated differentiation?
2. Can the developer articulate what makes this different or better?
3. Is there evidence of competitive awareness?

Respond with one of these verdicts on a line by itself:
- CLEARED: developer articulates clear differentiation
- CHALLENGED: partial differentiation — developer should explain further
- BLOCKED: idea duplicates an existing well-known tool with no stated differentiation

Then briefly explain your reasoning."""


class ResearcherRole(BaseRole):
    name = "Researcher"
    description = "Checks for existing solutions and competitive landscape"
    intent_applicability: ClassVar[list[IntentType]] = ["product"]

    def run(
        self,
        idea_text: str,
        previous_results: list[RoleResult],  # noqa: ARG002
        provider: BaseProvider,
    ) -> RoleResult:
        prompt = _PROMPT.format(idea_text=idea_text)
        response = provider.generate(prompt)
        verdict = parse_verdict(response)
        return RoleResult(
            role_name=self.name,
            verdict=verdict,
            questions_asked=[
                "Does this duplicate an existing tool with no differentiation?",
                "Can the developer articulate what makes this different?",
            ],
            summary=response[:500],
        )
