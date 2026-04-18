from speclearn.providers.base import BaseProvider
from speclearn.stacks.base import BaseStack


def generate_learn(
    phase_num: int,
    stack: BaseStack,
    plan_text: str,
    provider: BaseProvider,
) -> str:
    base_content = stack.get_learn_content(phase_num)
    phase = stack.get_phases()[phase_num - 1]
    prompt = f"""\
Phase {phase_num} — {phase.name}

Base learning content:
{base_content}

Project plan context:
{plan_text[:2000]}

Enhance the learning content above with 1-2 project-specific insights
for this exact project. Keep the four sections intact. Add a fifth section:

## Project-specific notes
(2-3 sentences specific to this project's constraints)

Return the full enhanced LEARN.md content.
"""
    system = "You are a senior developer writing teaching material."
    return provider.generate(prompt, system=system)
