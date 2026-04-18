from speclearn.providers.base import BaseProvider
from speclearn.stacks.base import BaseStack


def generate_rules(
    idea: str,
    stack: BaseStack,
    provider: BaseProvider,
) -> str:
    base_rules = stack.get_rules()
    prompt = f"""\
Stack rules (base):
{base_rules}

Project idea:
{idea}

Add a "## Project-specific rules" section at the end with 3-5 rules
derived from this specific project's constraints. Return the full rules
document (base rules + project-specific section).
"""
    system = "You are a technical spec writer. Return a RULES.md document."
    return provider.generate(prompt, system=system)
