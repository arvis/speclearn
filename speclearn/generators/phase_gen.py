from speclearn.stacks.base import BaseStack


def generate_phases(plan_text: str, stack: BaseStack) -> list[str]:  # noqa: ARG001
    results: list[str] = []
    for phase in stack.get_phases():
        tasks_block = "\n".join(f"- {t}" for t in phase.tasks)
        owasp_block = "\n".join(f"- {o}" for o in phase.owasp_checks)
        criteria_block = "\n".join(f"- {d}" for d in phase.done_criteria)
        content = f"""\
# Phase {phase.number} — {phase.name}

{phase.description}

## Tasks
{tasks_block}

## Suggested opening prompt
{phase.suggested_prompt}

## OWASP checks
{owasp_block}

## Done criteria
{criteria_block}
"""
        results.append(content)
    return results
