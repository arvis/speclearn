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
    phase_names = "\n".join(
        f"  Phase {p.number} — {p.name}" for p in stack.get_phases()
    )
    prompt = f"""\
Project idea:
{idea}

Stack: {stack.name}

Planning review results:
{role_summary if role_summary else "No role results recorded."}

Generate a structured PLAN.md with exactly these sections:

## 1. Project Overview
What is being built, who it is for, and what it is not.

## 2. Phase Breakdown
Use exactly these phases in order, with the heading "### Phase N — Name" for each:
{phase_names}

For each phase, add 2-3 project-specific tasks that apply to this exact project based on the idea.

## 3. Known Risks
List 3-5 concrete risks for this project.
"""
    system = "You are a technical spec writer. Generate a structured PLAN.md."
    return provider.generate(prompt, system=system)
