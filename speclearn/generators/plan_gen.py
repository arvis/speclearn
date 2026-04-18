from speclearn.providers.base import BaseProvider
from speclearn.roles.base import RoleResult
from speclearn.stacks.base import BaseStack


def generate_plan(
    idea: str,
    stack: BaseStack,
    role_results: list[RoleResult],
    provider: BaseProvider,
) -> str:
    role_summary = "\n".join(
        f"- {r.role_name}: {r.verdict}" + (f" — {r.summary}" if r.summary else "")
        for r in role_results
    )
    prompt = f"""\
Project idea:
{idea}

Stack: {stack.name}

Planning review results:
{role_summary if role_summary else "No role results recorded."}

Generate a structured PLAN.md with these sections:
1. Project Overview
2. Phase Breakdown (use the {stack.phase_count}-phase build order for {stack.name})
3. Known Risks
"""
    system = "You are a technical spec writer. Generate a structured PLAN.md."
    return provider.generate(prompt, system=system)
