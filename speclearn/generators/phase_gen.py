import re

from speclearn.stacks.base import BaseStack


def _extract_phase_context(plan_text: str, phase_num: int) -> str:
    lines = plan_text.splitlines()
    relevant: list[str] = []
    capturing = False
    for line in lines:
        if re.search(rf"\bPhase\s+{phase_num}\b", line, re.IGNORECASE):
            capturing = True
            relevant.append(line)
        elif capturing:
            if re.match(r"^#{1,3}\s", line) and not re.search(
                rf"\bPhase\s+{phase_num}\b", line, re.IGNORECASE
            ):
                break
            relevant.append(line)
    return "\n".join(relevant[:12]).strip()


def generate_phases(plan_text: str, stack: BaseStack) -> list[str]:
    results: list[str] = []
    for phase in stack.get_phases():
        tasks_block = "\n".join(f"- {t}" for t in phase.tasks)
        owasp_block = "\n".join(f"- {o}" for o in phase.owasp_checks)
        criteria_block = "\n".join(f"- {d}" for d in phase.done_criteria)
        project_context = _extract_phase_context(plan_text, phase.number)
        context_section = (
            f"\n## Project context\n{project_context}\n" if project_context else ""
        )
        content = f"""\
# Phase {phase.number} — {phase.name}

{phase.description}
{context_section}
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
